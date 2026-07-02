# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-6. 얼굴 인식 — 얼굴 수 세기 + 위치 따라가기
--------------------------------------------------------
OpenCV에 내장된 Haar Cascade 얼굴 검출기를 사용합니다(추가 설치 불필요).
인공지능(기계학습) 모델이 어떻게 '패턴'을 찾는지 보여주는 예제입니다.
  * LED 숫자  : 화면에 보이는 얼굴 수
  * 파란 점   : 첫 번째 얼굴의 위치 (숫자 대신 위치 모드 [p])
조작: [p] 숫자/위치 모드 전환  |  [q] 종료
"""
import os

import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0

sense = SenseHat()


def load_cascade(name="haarcascade_frontalface_default.xml"):
    """OpenCV 내장 얼굴 검출 모델을 안전하게 불러오기 (별도 다운로드 불필요)"""
    candidates = []
    if hasattr(cv2, "data"):                              # 일반적인 경우
        candidates.append(os.path.join(cv2.data.haarcascades, name))
    candidates.append(os.path.join(                       # 예비 경로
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


def detect_faces(frame):
    """얼굴 사각형 목록 [(x, y, w, h), ...] 반환"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return CASCADE.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5,
                                    minSize=(60, 60))


def face_to_led(face, fw, fh):
    """얼굴 중심 → LED 좌표 (거울 모드)"""
    x, y, w, h = face
    cx, cy = x + w // 2, y + h // 2
    return 7 - min(7, cx * 8 // fw), min(7, cy * 8 // fh)


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("[p] 숫자/위치 모드 전환, [q] 종료")

    position_mode = False
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        fh, fw = frame.shape[:2]

        faces = detect_faces(frame)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 128, 0), 2)

        if position_mode:
            sense.clear()
            if len(faces) > 0:
                lx, ly = face_to_led(faces[0], fw, fh)
                sense.set_pixel(lx, ly, 0, 128, 255)     # 얼굴 위치 점
        else:
            n = min(9, len(faces))
            colour = (0, 255, 0) if n > 0 else (60, 60, 60)
            sense.show_letter(str(n), text_colour=colour)  # 얼굴 수

        cv2.putText(frame, "faces: %d" % len(faces), (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 128, 0), 2)
        cv2.imshow("Face detection (p=mode, q=quit)", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("p"):
            position_mode = not position_mode
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()


if __name__ == "__main__":
    main()
