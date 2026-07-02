# -*- coding: utf-8 -*-
"""
[2단계] 2-2. 색으로 보는 온도계
-------------------------------
조건문으로 온도 구간마다 다른 색을 표시합니다.
온도 슬라이더를 움직여 경계값(10도, 28도)을 넘겨 보세요.
30초 동안 실행된 뒤 저절로 끝납니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

COLD = (0, 80, 255)      # 파랑: 10도 미만
GOOD = (0, 220, 0)       # 초록: 10~28도
HOT = (255, 30, 0)       # 빨강: 28도 초과

end_time = time.time() + 30           # 30초 타이머
while time.time() < end_time:
    t = sense.get_temperature()
    if t > 28:
        sense.clear(HOT)
    elif t < 10:
        sense.clear(COLD)
    else:
        sense.clear(GOOD)
    time.sleep(0.2)

sense.clear()
print("온도계 종료")
