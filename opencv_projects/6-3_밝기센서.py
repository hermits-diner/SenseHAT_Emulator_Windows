# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-3. 웹캠 = 가상 조도 센서
-------------------------------------
Sense HAT에는 조도(밝기) 센서가 없지만, 웹캠으로 만들 수 있습니다!
프레임의 평균 밝기(0~255)를 계산해 LED 막대그래프로 표시하고,
너무 어두우면 경고를 띄웁니다. "센서 = 물리량을 숫자로 바꾸는 장치"
라는 본질을 배우는 예제입니다. 카메라를 손으로 가려 보세요.
조작: [q] 종료
"""
import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0
DARK_LEVEL = 50          # 이보다 어두우면 경고 (0~255)

sense = SenseHat()


def brightness_of(frame):
    """프레임의 평균 밝기 (0~255)"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return float(gray.mean())


def draw_bar(level):
    """밝기(0~255)를 세로 막대(0~8칸)로 표시, 어두우면 노랑→빨강"""
    filled = round(level / 255 * 8)
    colour = (255, 200, 0) if level >= DARK_LEVEL else (255, 0, 0)
    pixels = []
    for y in range(8):
        for x in range(8):
            pixels.append(colour if (7 - y) < filled else (0, 0, 0))
    sense.set_pixels(pixels)


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("카메라를 손으로 가려 보세요. [q] 종료")

    dark_before = False
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        level = brightness_of(frame)
        draw_bar(level)

        dark_now = level < DARK_LEVEL
        if dark_now and not dark_before:      # 어두워지는 '순간'만 알림
            print("어두워졌습니다! (밝기 %.0f)" % level)
        dark_before = dark_now

        cv2.putText(frame, "brightness: %.0f" % level, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        cv2.imshow("Light sensor (q=quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()


if __name__ == "__main__":
    main()
