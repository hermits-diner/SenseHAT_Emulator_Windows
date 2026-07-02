# -*- coding: utf-8 -*-
"""
[2단계] 2-3. 습도 막대그래프
----------------------------
습도(0~100%)를 8칸 세로 막대로 나타냅니다.
값을 화면 범위(0~8칸)로 바꾸는 '비율 변환'이 핵심입니다.
    칸 수 = round(습도 / 100 * 8)
습도 슬라이더를 움직이면 막대가 오르내립니다. (30초 후 종료)
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

BAR = (0, 150, 255)      # 막대 색
OFF = (0, 0, 0)

end_time = time.time() + 30
while time.time() < end_time:
    h = sense.get_humidity()
    filled = round(h / 100 * 8)       # 0~100% -> 0~8칸

    pixels = []
    for y in range(8):                # y=0(위) ~ y=7(아래)
        for x in range(8):
            # 아래에서부터 filled칸 만큼 켜기
            if (7 - y) < filled:
                pixels.append(BAR)
            else:
                pixels.append(OFF)
    sense.set_pixels(pixels)
    time.sleep(0.2)

sense.clear()
print("그래프 종료")
