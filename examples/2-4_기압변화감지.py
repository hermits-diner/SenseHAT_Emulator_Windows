# -*- coding: utf-8 -*-
"""
[2단계] 2-4. 기압 변화 감지 (날씨 예보의 원리)
----------------------------------------------
직전 측정값과 비교해 기압이 오르는지(↑ 맑아짐), 내리는지(↓ 흐려짐)
화살표로 표시합니다. '이전 값 기억하기' 패턴을 연습합니다.
기압 슬라이더를 천천히 움직여 보세요. (30초 후 종료)
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

B = (0, 0, 0)
UP = (255, 200, 0)       # 상승: 노랑 화살표
DN = (80, 80, 255)       # 하강: 파랑 화살표

arrow_up = [
    B, B, B, UP, UP, B, B, B,
    B, B, UP, UP, UP, UP, B, B,
    B, UP, B, UP, UP, B, UP, B,
    B, B, B, UP, UP, B, B, B,
    B, B, B, UP, UP, B, B, B,
    B, B, B, UP, UP, B, B, B,
    B, B, B, UP, UP, B, B, B,
    B, B, B, UP, UP, B, B, B,
]
# 위 그림을 거꾸로 뒤집고 색만 바꾸면 아래 화살표가 됩니다
arrow_down = [DN if c == UP else B for c in reversed(arrow_up)]

prev = sense.get_pressure()          # 처음 값 기억
end_time = time.time() + 30

while time.time() < end_time:
    time.sleep(1)
    now = sense.get_pressure()
    diff = now - prev
    print("기압 %7.1f mbar (변화 %+.1f)" % (now, diff))

    if diff > 0.5:
        sense.set_pixels(arrow_up)       # 기압 상승
    elif diff < -0.5:
        sense.set_pixels(arrow_down)     # 기압 하강
    else:
        sense.clear(0, 40, 0)            # 변화 없음: 어두운 초록
    prev = now

sense.clear()
print("관측 종료")
