# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-8. 필터 카메라 — 사진 앱 필터의 원리      난이도 ★★☆☆
------------------------------------------------------------------
스마트폰 카메라 필터가 어떻게 동작하는지 배웁니다.
영상 = 숫자 배열이므로, 배열 계산이 곧 필터입니다.
  [1] 원본  [2] 모자이크(픽셀화)  [3] 스케치(윤곽선)  [4] 색반전
LED에는 현재 필터 번호가 표시됩니다.
조작: 숫자키 [1]~[4] 필터 전환  /  [q] 종료
"""
import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0

sense = SenseHat()


def mosaic(frame, block=16):
    """모자이크: 줄였다가 다시 키우면 픽셀이 뭉개짐 (6-2와 같은 원리!)"""
    h, w = frame.shape[:2]
    small = cv2.resize(frame, (w // block, h // block),
                       interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)


def sketch(frame):
    """스케치: 경계선(edge)만 남기고 흑백 반전"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)                 # 경계선 검출
    return cv2.cvtColor(255 - edges, cv2.COLOR_GRAY2BGR)


def invert(frame):
    """색반전: 255에서 빼면 보색이 됨 (필름 네거티브)"""
    return 255 - frame


FILTERS = {1: ("original", lambda f: f),
           2: ("mosaic", mosaic),
           3: ("sketch", sketch),
           4: ("invert", invert)}


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("[1]원본 [2]모자이크 [3]스케치 [4]색반전 / [q] 종료")

    mode = 1
    sense.show_letter("1", text_colour=(0, 200, 255))
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        name, fn = FILTERS[mode]
        out = fn(frame)
        cv2.putText(out, name, (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.9, (0, 255, 0), 2)
        cv2.imshow("Filter camera (1-4, q=quit)", out)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("1"), ord("2"), ord("3"), ord("4")):
            mode = key - ord("0")
            sense.show_letter(str(mode), text_colour=(0, 200, 255))
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()


if __name__ == "__main__":
    main()
