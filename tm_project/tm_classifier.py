# -*- coding: utf-8 -*-
"""
tm_classifier.py — Teachable Machine TFLite 모델 래퍼
=====================================================
같은 코드가 두 환경에서 동작하도록 인터프리터를 자동 선택합니다.
  * 라즈베리파이 : tflite-runtime  (pip install tflite-runtime)
  * 윈도우       : tensorflow      (pip install tensorflow)

Teachable Machine 내보내기:
  이미지 프로젝트 → 모델 내보내기 → [Tensorflow Lite] 탭 → 부동 소수점
  → 다운로드한 zip 안의 model_unquant.tflite 와 labels.txt 를
    이 폴더에 복사하세요.
"""

import os

import numpy as np


def _load_interpreter(model_path):
    """tflite-runtime(파이) 우선, 없으면 tensorflow(윈도우) 사용"""
    try:
        from tflite_runtime.interpreter import Interpreter      # 라즈베리파이
        return Interpreter(model_path=model_path)
    except ImportError:
        import tensorflow as tf                                 # 윈도우 PC
        return tf.lite.Interpreter(model_path=model_path)


class TMClassifier(object):
    """Teachable Machine 이미지 분류 모델

    사용법:
        clf = TMClassifier()          # model_unquant.tflite / labels.txt 자동 탐색
        if clf.available:
            label, confidence = clf.predict(frame_bgr)
    """

    MODEL_CANDIDATES = ("model_unquant.tflite", "model.tflite")
    LABELS_FILE = "labels.txt"

    def __init__(self, model_path=None, labels_path=None):
        base = os.path.dirname(os.path.abspath(__file__))
        if model_path is None:
            for name in self.MODEL_CANDIDATES:
                cand = os.path.join(base, name)
                if os.path.exists(cand):
                    model_path = cand
                    break
        if labels_path is None:
            labels_path = os.path.join(base, self.LABELS_FILE)

        self.available = False
        self.labels = []
        self._why = ""

        if model_path is None or not os.path.exists(model_path):
            self._why = ("모델 파일이 없습니다. Teachable Machine에서 내보낸 "
                         "model_unquant.tflite 를 이 폴더에 넣으세요.")
            return
        if not os.path.exists(labels_path):
            self._why = "labels.txt 가 없습니다. 모델 zip 안의 파일을 함께 복사하세요."
            return

        # labels.txt: "0 클래스이름" 형식 (TM 기본)
        with open(labels_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(" ", 1)
                self.labels.append(parts[1] if len(parts) == 2 else parts[0])

        try:
            self.interpreter = _load_interpreter(model_path)
        except ImportError:
            self._why = ("TFLite 실행기가 없습니다. 윈도우: pip install tensorflow / "
                         "라즈베리파이: pip install tflite-runtime")
            return

        self.interpreter.allocate_tensors()
        self._in = self.interpreter.get_input_details()[0]
        self._out = self.interpreter.get_output_details()[0]
        _, self.h, self.w, _ = self._in["shape"]
        self.available = True
        print("TM 모델 로드 완료: 입력 %dx%d, 클래스 %s"
              % (self.w, self.h, self.labels))

    @property
    def reason(self):
        """available이 False인 이유"""
        return self._why

    def predict(self, frame_bgr):
        """OpenCV BGR 프레임 → (라벨, 신뢰도 0~1)"""
        import cv2
        img = cv2.resize(frame_bgr, (self.w, self.h))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        if self._in["dtype"] == np.uint8:                 # 양자화 모델
            data = np.expand_dims(img, 0).astype(np.uint8)
        else:                                             # 부동소수점 모델(TM 기본)
            data = (np.expand_dims(img, 0).astype(np.float32) / 127.5) - 1.0

        self.interpreter.set_tensor(self._in["index"], data)
        self.interpreter.invoke()
        scores = self.interpreter.get_tensor(self._out["index"])[0]

        if scores.dtype == np.uint8:                      # 양자화 출력 정규화
            scores = scores.astype(np.float32) / 255.0

        idx = int(np.argmax(scores))
        return self.labels[idx], float(scores[idx])


if __name__ == "__main__":
    clf = TMClassifier()
    print("사용 가능:", clf.available, "| 사유:", clf.reason or "-")
