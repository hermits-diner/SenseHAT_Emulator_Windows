# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-1. 웹캠 기본 — 카메라 열기, 보기, 사진 찍기
--------------------------------------------------------
모든 웹캠 프로젝트의 출발점입니다.
  * cv2.VideoCapture(0) : 카메라 열기 (C270 등 USB 웹캠)
  * cap.read()          : 프레임(사진) 한 장 읽기 — 초당 수십 번 반복
  * LED에는 녹화 표시(REC)처럼 빨간 점이 깜빡입니다.
조작: [s] 사진 저장  /  [q] 종료
라즈베리파이에서도 같은 코드가 그대로 동작합니다.
"""
import time

import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0     # 카메라가 여러 개면 1, 2, ...

sense = SenseHat()


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다. CAMERA_INDEX를 확인하세요.")
        return

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("카메라 해상도: %dx%d" % (w, h))
    print("[s] 사진 저장 / [q] 종료")

    count = 0
    while True:
        ok, frame = cap.read()          # 프레임 한 장 읽기
        if not ok:
            break

        # LED 왼쪽 위에 REC 점 깜빡이기 (1초 주기)
        blink = int(time.time() * 2) % 2 == 0
        sense.set_pixel(0, 0, (255, 0, 0) if blink else (0, 0, 0))

        cv2.imshow("Webcam (s=save, q=quit)", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("s"):
            count += 1
            name = "photo_%02d.jpg" % count
            cv2.imwrite(name, frame)    # 사진 파일로 저장
            print("저장:", name)
            sense.show_letter("S", text_colour=(0, 255, 0))
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()


if __name__ == "__main__":
    main()
