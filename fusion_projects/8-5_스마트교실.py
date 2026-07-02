# -*- coding: utf-8 -*-
"""
[융합편] 8-5. 스마트 교실 관리 시스템                    난이도 ★★★★
  구성: 웹캠(밝기) + SenseHAT 센서 + LED + 스피커
------------------------------------------------------------------
IoT 스마트홈의 원리를 교실 버전으로 구현합니다.
여러 센서를 '규칙(rule)'으로 결합해 상황을 판단하고 안내 방송을 합니다.
  * 웹캠 밝기 < 기준  → "조명을 켜 주세요"     (LED: 노랑 전구)
  * 온도 > 30도       → "에어컨을 켜 주세요"   (LED: 빨강)
  * 습도 < 30%        → "가습기가 필요합니다"  (LED: 파랑 물방울)
  * 모두 정상         → 초록 체크
슬라이더와 카메라 가리기로 상황을 연출해 보세요. [q] 종료
"""
import time

import cv2
from sense_hat import SenseHat
from audio_out import speak

CAMERA_INDEX = 0
DARK_LEVEL = 60          # 웹캠 평균 밝기 기준
SPEAK_COOLDOWN = 15.0    # 같은 안내 반복 최소 간격(초)

sense = SenseHat()


def check_rules(brightness, temp, humi):
    """상태 점검 → (문제 목록, LED 색). 규칙을 추가해 보세요!"""
    issues = []
    if brightness < DARK_LEVEL:
        issues.append(("light", "교실이 어둡습니다. 조명을 켜 주세요.",
                       (255, 200, 0)))
    if temp > 30:
        issues.append(("hot", "실내 온도가 높습니다. 에어컨을 켜 주세요.",
                       (255, 0, 0)))
    if humi < 30:
        issues.append(("dry", "공기가 건조합니다. 가습기가 필요합니다.",
                       (0, 120, 255)))
    return issues


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("슬라이더/카메라로 상황을 만들어 보세요. [q] 종료")
    speak("스마트 교실 시스템을 시작합니다.")

    last_spoken = {}                        # 안내별 마지막 방송 시각

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = float(gray.mean())
        temp = sense.get_temperature()
        humi = sense.get_humidity()

        issues = check_rules(brightness, temp, humi)

        if issues:
            key, msg, colour = issues[0]     # 가장 앞의 문제부터 처리
            sense.clear(colour)
            now = time.time()
            if now - last_spoken.get(key, 0) > SPEAK_COOLDOWN:
                speak(msg)
                print("안내:", msg)
                last_spoken[key] = now
        else:
            sense.clear(0, 60, 0)            # 모두 정상: 어두운 초록

        cv2.putText(frame,
                    "bright %.0f | temp %.1fC | humi %.0f%% | issues %d"
                    % (brightness, temp, humi, len(issues)),
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imshow("Smart classroom (q=quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    sense.clear()
    speak("스마트 교실 시스템을 종료합니다.", blocking=True)


if __name__ == "__main__":
    main()
