# -*- coding: utf-8 -*-
"""
[1단계] 1-2. 글자와 메시지
--------------------------
show_letter()  : 글자 한 개 표시
show_message() : 문자열을 오른쪽에서 왼쪽으로 스크롤 (끝날 때까지 대기)
scroll_speed가 작을수록 빠릅니다. LED 폰트는 영문/숫자/기호만 지원합니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

# 글자 한 개씩 표시
for ch in "ABC123":
    sense.show_letter(ch, text_colour=(255, 220, 0))
    time.sleep(0.6)

# 메시지 스크롤 (색 지정)
sense.show_message("Hello, Sense HAT!",
                   scroll_speed=0.06,
                   text_colour=(0, 255, 100),
                   back_colour=(0, 0, 30))

# 센서값을 문자열로 만들어 표시할 수도 있습니다
t = sense.get_temperature()
sense.show_message("T=%.1fC" % t, scroll_speed=0.06,
                   text_colour=(255, 100, 0))
