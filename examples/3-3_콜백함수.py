# -*- coding: utf-8 -*-
"""
[3단계] 3-3. 콜백 함수 방식
---------------------------
wait_for_event()처럼 기다리는 대신, "이 방향이 눌리면 이 함수를 실행해줘"
하고 등록해 두는 방식입니다(이벤트 기반 프로그래밍).
메인 코드는 다른 일(시계 세기)을 하면서도 조이스틱에 반응합니다.
(30초 후 종료)
"""
from sense_hat import SenseHat
import time

sense = SenseHat()


def go_red(event):
    if event.action == "pressed":
        sense.clear(255, 0, 0)


def go_blue(event):
    if event.action == "pressed":
        sense.clear(0, 0, 255)


def go_off(event):
    if event.action == "pressed":
        sense.clear()


sense.stick.direction_left = go_red      # 왼쪽  -> 빨강
sense.stick.direction_right = go_blue    # 오른쪽 -> 파랑
sense.stick.direction_middle = go_off    # 가운데 -> 끄기

print("왼쪽/오른쪽/가운데 조이스틱을 눌러 보세요.")
for sec in range(30, 0, -1):             # 메인 코드는 카운트다운 중
    print("남은 시간:", sec)
    time.sleep(1)

sense.clear()
print("종료!")
