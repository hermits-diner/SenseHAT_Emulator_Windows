# -*- coding: utf-8 -*-
"""
[1단계] 1-3. 픽셀 아트
----------------------
set_pixels()에 64개의 색 리스트를 넣으면 화면 전체를 한 번에 그립니다.
변수 이름을 색 약자로 정하면 8x8 그림을 코드로 '그릴' 수 있습니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

R = (255, 0, 0)        # 빨강
W = (255, 255, 255)    # 흰색
K = (0, 0, 0)          # 꺼짐(검정)
G = (0, 200, 0)        # 초록

# 하트
heart = [
    K, R, R, K, K, R, R, K,
    R, R, R, R, R, R, R, R,
    R, R, R, R, R, R, R, R,
    R, R, R, R, R, R, R, R,
    K, R, R, R, R, R, R, K,
    K, K, R, R, R, R, K, K,
    K, K, K, R, R, K, K, K,
    K, K, K, K, K, K, K, K,
]

# 클로버
clover = [
    K, G, G, K, K, G, G, K,
    G, G, G, G, G, G, G, G,
    G, G, G, G, G, G, G, G,
    K, G, G, G, G, G, G, K,
    K, K, G, G, G, G, K, K,
    K, K, K, G, G, K, K, K,
    K, K, G, G, G, K, K, K,
    K, G, G, K, K, K, K, K,
]

for _ in range(3):                 # 두 그림을 번갈아 표시
    sense.set_pixels(heart)
    time.sleep(0.8)
    sense.set_pixels(clover)
    time.sleep(0.8)

sense.clear()
