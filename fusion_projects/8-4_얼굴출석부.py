# -*- coding: utf-8 -*-
"""
[융합편] 8-4. 얼굴 감지 출석부                           난이도 ★★★★
  구성: 웹캠(얼굴 감지) + SenseHAT LED + 스피커 + CSV 기록
------------------------------------------------------------------
화면 속 얼굴 수를 세어 LED에 표시하고, 인원이 바뀌면 음성으로
알려주며 CSV에 기록합니다. '입력→처리→다중 출력→저장'의
완전한 파이프라인 예제입니다. (기록은 데이터과학 수업에서 분석!)
조작: [q] 종료
"""
import csv
import os
import time

import cv2
from sense_hat import SenseHat
from audio_out import speak

CAMERA_INDEX = 0
LOGFILE = "face_log.csv"
STABLE_TIME = 1.5        # 인원 수가 이 시간 이상 유지될 때만 인정(오탐 방지)

sense = SenseHat()


def load_cascade(name="haarcascade_frontalface_default.xml"):
    """OpenCV 내장 얼굴 검출 모델을 안전하게 불러오기 (별도 다운로드 불필요)"""
    candidates = []
    if hasattr(cv2, "data"):
        candidates.append(os.path.join(cv2.data.haarcascades, name))
    candidates.append(os.path.join(
        os.path.dirname(cv2.__file__), "data", name))
    for path in candidates:
        if os.path.exists(path):
            c = cv2.CascadeClassifier(path)
            if not c.empty():
                return c
    raise SystemExit(
        "[오류] 얼굴 인식 모델(haarcascade)을 찾을 수 없습니다.\n"
        "OpenCV 설치가 불완전하거나 중복 설치된 상태입니다. 해결 방법:\n"
        "  pip uninstall -y opencv-python opencv-contrib-python opencv-python-headless\n"
        "  pip install opencv-python --upgrade\n"
        "그 후 '환경점검.py'를 실행해 [얼굴 모델] 항목이 OK인지 확인하세요.")


CASCADE = load_cascade()


def count_faces(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = CASCADE.detectMultiScale(gray, 1.2, 5, minSize=(60, 60))
    return faces


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("얼굴 수 변화를 기록합니다. [q] 종료")
    speak("얼굴 출석부를 시작합니다.")

    confirmed = 0            # 확정된 인원
    candidate = 0            # 새로 관측된 인원(안정화 대기)
    since = time.time()

    with open(LOGFILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["시각", "인원"])

        while True:
            ok, frame = cap.read()
            if not ok:
                break

            faces = count_faces(frame)
            n = len(faces)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h),
                              (255, 128, 0), 2)

            # 인원 수 안정화: 같은 값이 STABLE_TIME 유지될 때만 확정
            if n != candidate:
                candidate = n
                since = time.time()
            elif candidate != confirmed and \
                    time.time() - since > STABLE_TIME:
                diff = candidate - confirmed
                confirmed = candidate
                writer.writerow([time.strftime("%H:%M:%S"), confirmed])
                f.flush()
                if diff > 0:
                    speak("%d명이 들어왔습니다. 현재 %d명입니다."
                          % (diff, confirmed))
                else:
                    speak("%d명이 나갔습니다. 현재 %d명입니다."
                          % (-diff, confirmed))
                print("인원 변경:", confirmed)

            colour = (0, 255, 0) if confirmed > 0 else (60, 60, 60)
            sense.show_letter(str(min(9, confirmed)), text_colour=colour)

            cv2.putText(frame, "faces: %d (confirmed %d)" % (n, confirmed),
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                        (255, 128, 0), 2)
            cv2.imshow("Face attendance (q=quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()
    print("기록 저장:", LOGFILE)


if __name__ == "__main__":
    main()
