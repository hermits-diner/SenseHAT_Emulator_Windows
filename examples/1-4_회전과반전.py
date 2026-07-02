# -*- coding: utf-8 -*-
"""
[1단계] 1-4. 회전과 반전
------------------------
set_rotation(각도) : 화면을 0/90/180/270도로 회전 (거치 방향에 맞출 때 사용)
flip_h() / flip_v(): 좌우/상하 반전
low_light          : 저조도 모드 (LED 밝기를 어둡게)
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

sense.show_letter("F", text_colour=(0, 200, 255))   # 방향을 알기 쉬운 글자
time.sleep(1)

for angle in (90, 180, 270, 0):     # 90도씩 회전
    sense.set_rotation(angle)
    time.sleep(1)

sense.flip_h()                      # 좌우 반전 (거울)
time.sleep(1)
sense.flip_v()                      # 상하 반전
time.sleep(1)

sense.low_light = True              # 어두운 교실에서 눈부심 줄이기
time.sleep(1.5)
sense.low_light = False

sense.clear()
