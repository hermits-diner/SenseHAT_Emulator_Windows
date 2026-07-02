# -*- coding: utf-8 -*-
"""
[4단계] 4-3. LED 나침반
-----------------------
get_compass()가 알려주는 방위각(0~360도)에 따라
화면 가장자리에 '북쪽' 점을 표시합니다.
삼각함수(sin, cos)로 각도를 좌표로 바꿉니다.
에뮬레이터에서는 Yaw 슬라이더를 돌려 보세요. (30초 후 종료)
"""
from sense_hat import SenseHat
import math
import time

sense = SenseHat()

end_time = time.time() + 30
while time.time() < end_time:
    angle = sense.get_compass()               # 방위각 (도)
    rad = math.radians(angle)

    # 중심(3.5, 3.5)에서 반지름 3.4만큼 떨어진 원 위의 점
    x = int(round(3.5 + 3.4 * math.sin(rad)))
    y = int(round(3.5 - 3.4 * math.cos(rad)))
    x = max(0, min(7, x))
    y = max(0, min(7, y))

    sense.clear()
    sense.set_pixel(3, 3, 60, 60, 60)         # 중심 표시(회색 4칸)
    sense.set_pixel(4, 3, 60, 60, 60)
    sense.set_pixel(3, 4, 60, 60, 60)
    sense.set_pixel(4, 4, 60, 60, 60)
    sense.set_pixel(x, y, 255, 0, 0)          # 북쪽 = 빨간 점
    time.sleep(0.15)

sense.clear()
print("나침반 종료")
