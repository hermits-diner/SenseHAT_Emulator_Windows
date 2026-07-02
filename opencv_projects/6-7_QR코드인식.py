# -*- coding: utf-8 -*-
"""
[OpenCV편] 6-7. QR코드 인식 — 출석 체크기          난이도 ★★★☆
--------------------------------------------------------------
OpenCV 내장 QR 검출기(cv2.QRCodeDetector)를 사용합니다. 추가 설치 없음!
QR코드를 카메라에 보여주면 내용을 읽어 출석부(CSV)에 기록하고
LED에 체크 표시가 나타납니다. (같은 QR은 한 번만 기록)
  * QR 만들기: 네이버/구글에 'QR코드 생성' 검색 → 이름 입력 → 화면에 표시
조작: [q] 종료
"""
import csv
import time

import cv2
from sense_hat import SenseHat

CAMERA_INDEX = 0
LOGFILE = "attendance.csv"

sense = SenseHat()
detector = cv2.QRCodeDetector()

G = (0, 255, 0)
K = (0, 0, 0)
CHECK = [                    # 체크(V) 아이콘
    K, K, K, K, K, K, K, G,
    K, K, K, K, K, K, G, K,
    K, K, K, K, K, G, K, K,
    G, K, K, K, G, K, K, K,
    K, G, K, G, K, K, K, K,
    K, K, G, K, K, K, K, K,
    K, K, K, K, K, K, K, K,
    K, K, K, K, K, K, K, K,
]


def decode_qr(frame):
    """프레임에서 QR 내용 문자열(없으면 빈 문자열) 반환"""
    text, points, _ = detector.detectAndDecode(frame)
    return text, points


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("QR코드를 카메라에 보여주세요. [q] 종료")

    checked = set()                                  # 이미 기록한 QR
    with open(LOGFILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["시각", "내용"])

        while True:
            ok, frame = cap.read()
            if not ok:
                break

            text, points = decode_qr(frame)
            if points is not None:                   # QR 위치 표시
                pts = points[0].astype(int)
                for i in range(4):
                    cv2.line(frame, tuple(pts[i]), tuple(pts[(i + 1) % 4]),
                             (0, 255, 0), 3)

            if text and text not in checked:         # 새 QR만 기록
                checked.add(text)
                now = time.strftime("%H:%M:%S")
                writer.writerow([now, text])
                f.flush()
                print("출석: %s (%s)" % (text, now))
                sense.set_pixels(CHECK)              # LED 체크 표시
            elif not text:
                sense.clear()

            cv2.putText(frame, "checked: %d" % len(checked), (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.imshow("QR attendance (q=quit)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()
    print("출석 인원: %d명 → %s" % (len(checked), LOGFILE))


if __name__ == "__main__":
    main()
