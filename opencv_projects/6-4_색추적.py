# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-4. 색 추적 — 초록색 물체로 LED 점 조종하기
-------------------------------------------------------
초록색 물체(펜 뚜껑, 포스트잇 등)를 카메라 앞에서 움직이면
LED의 점이 따라 움직입니다. 조이스틱 없이 '색'이 컨트롤러가 됩니다.
  * HSV 색공간 : 색상(H)·채도(S)·명도(V)로 색을 찾기 쉬움
  * cv2.inRange : 특정 색 범위만 남긴 마스크(흑백) 만들기
  * cv2.moments : 마스크의 무게중심(물체 위치) 계산
조작: [q] 종료  |  다른 색을 쓰려면 LOWER/UPPER 값을 바꿔 보세요.
"""
import cv2
import numpy as np
from sense_hat import SenseHat

CAMERA_INDEX = 0
LOWER = np.array([40, 80, 80])      # 초록색 HSV 하한 (H:40~85가 초록 계열)
UPPER = np.array([85, 255, 255])    # 초록색 HSV 상한
MIN_AREA = 500                      # 이보다 작은 덩어리는 무시(잡음)

sense = SenseHat()


def find_object(frame):
    """초록 물체의 중심 좌표 (cx, cy) 또는 None"""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, LOWER, UPPER)
    mask = cv2.erode(mask, None, iterations=2)     # 잡음 제거
    mask = cv2.dilate(mask, None, iterations=2)

    m = cv2.moments(mask)
    if m["m00"] < MIN_AREA:                        # 물체가 없거나 너무 작음
        return None, mask
    cx = int(m["m10"] / m["m00"])                  # 무게중심 공식
    cy = int(m["m01"] / m["m00"])
    return (cx, cy), mask


def to_led(cx, cy, w, h):
    """화면 좌표 → LED 좌표 (0~7), 거울 모드 반영"""
    x = 7 - min(7, cx * 8 // w)     # 좌우 반전(거울)
    y = min(7, cy * 8 // h)
    return x, y


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("초록색 물체를 카메라 앞에서 움직여 보세요. [q] 종료")

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]

        pos, mask = find_object(frame)
        sense.clear()
        if pos:
            cx, cy = pos
            lx, ly = to_led(cx, cy, w, h)
            sense.set_pixel(lx, ly, 0, 255, 0)
            cv2.circle(frame, (cx, cy), 15, (0, 255, 0), 3)

        cv2.imshow("Color tracking (q=quit)", frame)
        cv2.imshow("Mask", mask)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()


if __name__ == "__main__":
    main()
