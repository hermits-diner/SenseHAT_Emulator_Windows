# -*- coding: utf-8 -*-
"""
[3단계] 3-4. 반응속도 게임
--------------------------
화면이 초록색으로 바뀌는 순간 가운데 버튼을 누르세요!
time.time()으로 반응 시간을 잽니다. 너무 일찍 누르면 반칙!
"""
from sense_hat import SenseHat
import random
import time

sense = SenseHat()

print("빨간불에서 기다리다가, 초록불이 되면 가운데 버튼!")
sense.clear(255, 0, 0)                    # 빨간불: 대기

wait = random.uniform(2, 5)               # 2~5초 사이 임의 대기
start_wait = time.time()

early = False
while time.time() - start_wait < wait:    # 초록불 되기 전에 누르면 반칙
    for e in sense.stick.get_events():
        if e.action == "pressed":
            early = True
    if early:
        break
    time.sleep(0.01)

if early:
    sense.show_message("Too early!", scroll_speed=0.05,
                       text_colour=(255, 100, 0))
    print("반칙! 초록불이 되기 전에 눌렀어요.")
else:
    sense.clear(0, 255, 0)                # 초록불: 시작!
    t0 = time.time()
    while True:
        event = sense.stick.wait_for_event()
        if event.action == "pressed":
            break
    ms = (time.time() - t0) * 1000
    print("반응 속도: %.0f ms" % ms)
    sense.show_message("%d ms" % ms, scroll_speed=0.05,
                       text_colour=(255, 255, 0))

sense.clear()
