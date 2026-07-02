# -*- coding: utf-8 -*-
"""
[2단계] 2-1. 환경 센서값 읽기
-----------------------------
Sense HAT에는 온도, 습도, 기압 센서가 있습니다.
에뮬레이터에서는 보드 아래 슬라이더를 움직이면 값이 바뀝니다.
실행한 뒤 슬라이더를 움직이며 출력을 관찰해 보세요.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

for i in range(10):                       # 1초 간격으로 10번 읽기
    t = sense.get_temperature()           # 섭씨 온도
    h = sense.get_humidity()              # 상대 습도 %
    p = sense.get_pressure()              # 기압 mbar(hPa)
    print("%2d회 | 온도 %6.1f °C | 습도 %5.1f %% | 기압 %7.1f mbar"
          % (i + 1, t, h, p))
    time.sleep(1)

print("측정 끝!")
