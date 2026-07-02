# -*- coding: utf-8 -*-
"""
[4단계] 4-1. IMU 자세값 읽기
----------------------------
IMU(관성 측정 장치)는 보드의 기울기와 방향을 알려줍니다.
  yaw   : 좌우 회전 (방위, 0~360도)
  pitch : 앞뒤 기울기
  roll  : 좌우 기울기
에뮬레이터에서는 Yaw/Pitch/Roll 슬라이더로 조절합니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

for i in range(10):
    o = sense.get_orientation()               # 도(degree) 단위
    a = sense.get_accelerometer_raw()         # 중력 가속도(G) 성분
    print("yaw %6.1f°  pitch %6.1f°  roll %6.1f°  |  "
          "가속도 x=%+.2f y=%+.2f z=%+.2f"
          % (o["yaw"], o["pitch"], o["roll"], a["x"], a["y"], a["z"]))
    time.sleep(1)

print("z값이 1.0이면 보드가 수평(중력이 아래로만 작용)이라는 뜻입니다.")
