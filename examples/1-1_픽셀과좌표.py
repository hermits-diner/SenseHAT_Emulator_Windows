# -*- coding: utf-8 -*-
"""
[1단계] 1-1. 픽셀과 좌표
------------------------
LED 매트릭스는 8x8 = 64개의 픽셀로 이루어져 있습니다.
좌표는 (x, y)로 표현하며, 왼쪽 위가 (0, 0), 오른쪽 아래가 (7, 7)입니다.
색은 (빨강, 초록, 파랑) 각각 0~255 로 표현합니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

# 네 모서리에 서로 다른 색 켜기
sense.set_pixel(0, 0, 255, 0, 0)      # 왼쪽 위    : 빨강
sense.set_pixel(7, 0, 0, 255, 0)      # 오른쪽 위  : 초록
sense.set_pixel(0, 7, 0, 0, 255)      # 왼쪽 아래  : 파랑
sense.set_pixel(7, 7, 255, 255, 0)    # 오른쪽 아래: 노랑

time.sleep(2)

# 반복문으로 대각선 그리기
for i in range(8):
    sense.set_pixel(i, i, 255, 255, 255)   # 흰색 대각선
    time.sleep(0.2)

time.sleep(1)
sense.clear()          # 화면 끄기
