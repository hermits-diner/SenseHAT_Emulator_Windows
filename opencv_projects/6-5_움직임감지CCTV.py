# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-5. 움직임 감지 CCTV
--------------------------------
이전 프레임과 현재 프레임의 '차이'로 움직임을 감지하는 방범 카메라입니다.
움직임이 감지되면 LED가 빨갛게 번쩍이고 증거 사진을 자동 저장합니다.
  * cv2.absdiff : 두 프레임의 차이 영상
  * 차이가 큰 픽셀의 비율 > 기준 → "움직임 있음"
조작: 조이스틱 가운데(↵) = 경비 모드 켜기/끄기  |  [q] 종료
LED: 왼쪽 위 초록 점 = 경비 중 / 전체 빨강 = 침입 감지!
"""
import time

import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0
SENSITIVITY = 25        # 픽셀 차이 임계값 (작을수록 민감)
MOVE_RATIO = 0.02       # 바뀐 픽셀 비율이 2% 넘으면 움직임
SAVE_COOLDOWN = 3.0     # 증거 사진 저장 간격(초)

sense = SenseHat()


def motion_ratio(prev_gray, gray):
    """두 프레임 사이 '바뀐 픽셀'의 비율 (0.0~1.0)"""
    diff = cv2.absdiff(prev_gray, gray)
    _, thresh = cv2.threshold(diff, SENSITIVITY, 255, cv2.THRESH_BINARY)
    return cv2.countNonZero(thresh) / thresh.size, thresh


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("조이스틱 가운데(↵): 경비 모드 켜기/끄기, [q] 종료")

    armed = False
    prev_gray = None
    last_saved = 0.0
    saved = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)    # 잡음 완화

        # 조이스틱으로 경비 모드 토글
        for e in sense.stick.get_events():
            if e.direction == "middle" and e.action == "pressed":
                armed = not armed
                print("경비 모드:", "ON" if armed else "OFF")

        moving = False
        if prev_gray is not None:
            ratio, _ = motion_ratio(prev_gray, gray)
            moving = ratio > MOVE_RATIO
            cv2.putText(frame, "motion %.1f%%" % (ratio * 100), (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        prev_gray = gray

        # LED 표시 + 증거 사진
        if armed and moving:
            sense.clear(255, 0, 0)                    # 침입 감지!
            if time.time() - last_saved > SAVE_COOLDOWN:
                saved += 1
                name = "capture_%s.jpg" % time.strftime("%H%M%S")
                cv2.imwrite(name, frame)
                print("움직임 감지! 저장:", name)
                last_saved = time.time()
        else:
            sense.clear()
            if armed:
                sense.set_pixel(0, 0, 0, 255, 0)      # 경비 중 표시

        cv2.imshow("CCTV (q=quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()
    print("저장된 사진: %d장" % saved)


if __name__ == "__main__":
    main()
