# -*- coding: utf-8 -*-
"""
main.py — 웹캠 + Teachable Machine + Sense HAT + 스피커 종합 프로젝트
=====================================================================
[구성]  Logitech C270(웹캠) → TM 모델(분류) → Sense HAT LED(표시) → 스피커(음성)

윈도우에서는 Sense HAT 에뮬레이터로 시뮬레이션하고,
라즈베리파이에서는 실물 Sense HAT으로 "코드 수정 없이" 동일하게 동작합니다.

[동작]
  * TM 모델(model_unquant.tflite)이 있으면 → 인식된 클래스의 첫 글자와
    클래스별 색을 LED에 표시하고, 신뢰도를 맨 아래 줄 막대로 표시,
    클래스가 바뀔 때마다 음성으로 알려줍니다.
  * 모델이 없으면 → '밝기 감지 데모'로 동작해 파이프라인을 먼저
    테스트할 수 있습니다. (카메라를 손으로 가려 보세요)

[종료]  카메라 창에서 q 키 / Sense HAT 조이스틱 가운데(↵) 버튼
"""

import time

import cv2

from sense_hat import SenseHat
from tm_classifier import TMClassifier
from audio_out import speak

# ── 설정 ──────────────────────────────────────────────────────────
CAMERA_INDEX = 0            # C270이 두 번째 카메라면 1로
CONF_THRESHOLD = 0.70       # 이 신뢰도 이상일 때만 결과 인정
SPEAK_COOLDOWN = 2.0        # 같은 클래스 재안내 최소 간격(초)
CLASS_COLORS = [            # 클래스 순서별 LED 색
    (0, 255, 0), (255, 60, 0), (0, 120, 255), (255, 220, 0),
    (200, 0, 255), (0, 255, 200), (255, 255, 255), (255, 0, 120),
]

sense = SenseHat()
clf = TMClassifier()


def show_result(label, confidence, color):
    """클래스 첫 글자 + 아래 줄 신뢰도 막대"""
    letter = label.strip()[0].upper() if label.strip() else "?"
    sense.show_letter(letter, text_colour=color)
    bar = round(confidence * 8)                    # 신뢰도 0~1 → 0~8칸
    for x in range(8):
        c = color if x < bar else (0, 0, 0)
        sense.set_pixel(x, 7, c)


def brightness_demo(frame):
    """모델이 없을 때: 평균 밝기를 가상 조도 센서처럼 사용"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    level = float(gray.mean()) / 255.0             # 0(어두움)~1(밝음)
    if level < 0.25:
        return "dark", 1.0 - level
    return "bright", level


def wants_quit():
    """조이스틱 가운데 버튼 확인 (실물/에뮬레이터 공통)"""
    for e in sense.stick.get_events():
        if e.direction == "middle" and e.action == "pressed":
            return True
    return False


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다. CAMERA_INDEX를 확인하세요.")
        sense.show_letter("X", text_colour=(255, 0, 0))
        return

    if clf.available:
        mode = "Teachable Machine 분류"
        labels = clf.labels
    else:
        mode = "밝기 감지 데모 (모델 없음: %s)" % clf.reason
        labels = ["bright", "dark"]
    print("모드:", mode)
    print("종료: 카메라 창에서 q / 조이스틱 가운데 버튼")
    speak("시뮬레이션을 시작합니다.")

    last_label = None
    last_spoken = 0.0

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        # 1) 분류 (모델이 있으면 TM, 없으면 밝기 데모)
        if clf.available:
            label, conf = clf.predict(frame)
        else:
            label, conf = brightness_demo(frame)

        # 2) Sense HAT LED 표시
        if conf >= CONF_THRESHOLD:
            color = CLASS_COLORS[labels.index(label) % len(CLASS_COLORS)] \
                if label in labels else (128, 128, 128)
            show_result(label, conf, color)
        else:
            sense.clear(20, 20, 20)                # 낮은 신뢰도: 회색

        # 3) 스피커 안내 (클래스가 바뀌었을 때만, 쿨다운 적용)
        now = time.time()
        if (label != last_label and conf >= CONF_THRESHOLD
                and now - last_spoken > SPEAK_COOLDOWN):
            speak(label)
            print("인식: %-20s 신뢰도 %.0f%%" % (label, conf * 100))
            last_label = label
            last_spoken = now

        # 4) 카메라 미리보기 (인식 결과 자막 포함)
        cv2.putText(frame, "%s %.0f%%" % (label, conf * 100), (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        cv2.imshow("Camera (q=quit)", frame)

        # 5) 종료 체크
        if cv2.waitKey(1) & 0xFF == ord("q") or wants_quit():
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()
    speak("시뮬레이션을 종료합니다.", blocking=True)


if __name__ == "__main__":
    main()
