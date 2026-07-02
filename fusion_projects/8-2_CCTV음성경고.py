# -*- coding: utf-8 -*-
"""
[융합편] 8-2. 음성 경고 CCTV                             난이도 ★★★☆
  구성: 웹캠 + SenseHAT LED/조이스틱 + 스피커
------------------------------------------------------------------
6-5 움직임 감지에 '음성 경고'를 결합한 완성형 방범 시스템입니다.
움직임 감지 시: LED 빨강 + "경고, 움직임이 감지되었습니다" + 사진 저장
조작: 조이스틱 가운데(↵) = 경비 모드 켜기/끄기  /  [q] 종료
"""
import time

import cv2
from sense_hat import SenseHat
from audio_out import speak

CAMERA_INDEX = 0
SENSITIVITY = 25
MOVE_RATIO = 0.02
ALARM_COOLDOWN = 5.0        # 경고 최소 간격(초)

sense = SenseHat()


def motion_ratio(prev_gray, gray):
    diff = cv2.absdiff(prev_gray, gray)
    _, thresh = cv2.threshold(diff, SENSITIVITY, 255, cv2.THRESH_BINARY)
    return cv2.countNonZero(thresh) / thresh.size


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("↵ 경비 모드 토글 / [q] 종료")
    speak("방범 시스템 준비 완료.")

    armed = False
    prev_gray = None
    last_alarm = 0.0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        gray = cv2.GaussianBlur(
            cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (21, 21), 0)

        for e in sense.stick.get_events():
            if e.direction == "middle" and e.action == "pressed":
                armed = not armed
                speak("경비 모드를 시작합니다." if armed else "경비 모드를 해제합니다.")
                print("경비:", "ON" if armed else "OFF")

        moving = prev_gray is not None and \
            motion_ratio(prev_gray, gray) > MOVE_RATIO
        prev_gray = gray

        if armed and moving:
            sense.clear(255, 0, 0)
            if time.time() - last_alarm > ALARM_COOLDOWN:
                name = "alarm_%s.jpg" % time.strftime("%H%M%S")
                cv2.imwrite(name, frame)
                speak("경고! 움직임이 감지되었습니다.")
                print("침입 감지! 저장:", name)
                last_alarm = time.time()
        else:
            sense.clear()
            if armed:
                sense.set_pixel(0, 0, 0, 255, 0)

        cv2.imshow("Security CCTV (q=quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()
    speak("방범 시스템을 종료합니다.", blocking=True)


if __name__ == "__main__":
    main()
