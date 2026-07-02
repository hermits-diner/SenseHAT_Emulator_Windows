# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-2. 8x8 LED 미러링 — 세상에서 가장 저해상도 카메라
--------------------------------------------------------------
웹캠 영상을 8x8 픽셀로 줄여 LED 매트릭스에 실시간 표시합니다.
'해상도'와 '표본화(샘플링)'가 무엇인지 몸으로 이해하는 예제입니다.
  * cv2.resize(frame, (8, 8)) : 수십만 픽셀 → 단 64픽셀
  * OpenCV는 BGR 순서, Sense HAT은 RGB 순서 → 변환 필요!
조작: [q] 종료
"""
import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0

sense = SenseHat()


def frame_to_pixels(frame):
    """웹캠 프레임(BGR) → Sense HAT용 64개 [r, g, b] 리스트"""
    small = cv2.resize(frame, (8, 8), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)     # BGR → RGB
    return [[int(c) for c in px] for row in rgb for px in row]


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("LED 매트릭스가 8x8 화소 카메라가 됩니다! [q] 종료")

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)                   # 거울 모드(좌우 반전)
        sense.set_pixels(frame_to_pixels(frame))     # LED에 표시

        # 비교용: 원본과 8x8 확대본을 나란히 보여주기
        small = cv2.resize(frame, (8, 8), interpolation=cv2.INTER_AREA)
        big = cv2.resize(small, (240, 240), interpolation=cv2.INTER_NEAREST)
        cv2.imshow("Original (q=quit)", frame)
        cv2.imshow("8x8", big)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()


if __name__ == "__main__":
    main()
