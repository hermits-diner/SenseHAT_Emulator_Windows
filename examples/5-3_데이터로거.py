# -*- coding: utf-8 -*-
"""
[5단계] 5-3. 환경 데이터 로거 (종합 프로젝트)
---------------------------------------------
센서값을 주기적으로 CSV 파일에 기록합니다. (데이터과학 연계!)
기록이 끝나면 sensor_log.csv 파일이 생기고,
엑셀이나 판다스(pandas)로 열어 그래프를 그릴 수 있습니다.

  * 기록 중에는 LED에 진행 상황(초록 점)이 표시됩니다.
  * 에뮬레이터에서는 기록 중에 슬라이더를 움직여 데이터를 만드세요.
"""
from sense_hat import SenseHat
import csv
import time
from datetime import datetime

sense = SenseHat()

FILENAME = "sensor_log.csv"
INTERVAL = 2          # 측정 간격(초)
COUNT = 15            # 측정 횟수

with open(FILENAME, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["시각", "온도(C)", "습도(%)", "기압(mbar)"])   # 머리글

    for i in range(COUNT):
        now = datetime.now().strftime("%H:%M:%S")
        t = round(sense.get_temperature(), 1)
        h = round(sense.get_humidity(), 1)
        p = round(sense.get_pressure(), 1)

        writer.writerow([now, t, h, p])
        print("%s  온도 %5.1f  습도 %5.1f  기압 %7.1f  (%d/%d)"
              % (now, t, h, p, i + 1, COUNT))

        # 진행 상황을 LED로 표시 (64칸 중 몇 칸 찼는지)
        done = round((i + 1) / COUNT * 64)
        pixels = [(0, 200, 0)] * done + [(0, 0, 0)] * (64 - done)
        sense.set_pixels(pixels)

        time.sleep(INTERVAL)

sense.show_letter("V", text_colour=(0, 255, 0))    # 완료 표시
print("완료! '%s' 파일을 엑셀로 열어 보세요." % FILENAME)

# ── 심화: pandas가 설치되어 있다면 아래 주석을 풀어 그래프 그리기 ──
# import pandas as pd
# import matplotlib.pyplot as plt
# df = pd.read_csv(FILENAME)
# df.plot(x="시각", y=["온도(C)", "습도(%)"], marker="o")
# plt.show()
