# -*- coding: utf-8 -*-
"""
[5단계] 5-1. 미니 기상 스테이션 (종합 프로젝트)
-----------------------------------------------
2단계(센서) + 3단계(조이스틱)를 합친 프로젝트입니다.
조이스틱으로 화면 모드를 전환합니다.
  왼쪽/오른쪽 : 온도 -> 습도 -> 기압 모드 순환
  위쪽        : 현재 값을 메시지로 스크롤
  가운데      : 종료
모드마다 배경색과 막대그래프가 달라집니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()

MODES = ["temp", "humi", "pres"]
COLORS = {"temp": (255, 60, 0), "humi": (0, 150, 255), "pres": (180, 0, 255)}
mode_idx = 0
running = True


def read_value(mode):
    """모드별 (값, 최소, 최대, 단위) 반환"""
    if mode == "temp":
        return sense.get_temperature(), -30, 105, "C"
    if mode == "humi":
        return sense.get_humidity(), 0, 100, "%"
    return sense.get_pressure(), 260, 1260, "mb"


def draw(mode):
    """값을 0~8칸 막대로 그리기 (비율 변환)"""
    value, lo, hi, _ = read_value(mode)
    filled = round((value - lo) / (hi - lo) * 8)
    colour = COLORS[mode]
    pixels = []
    for y in range(8):
        for x in range(8):
            if x == 0:                      # 첫 열은 모드 표시등
                pixels.append(colour)
            elif (7 - y) < filled and x >= 2:
                pixels.append(colour)
            else:
                pixels.append((0, 0, 0))
    sense.set_pixels(pixels)


print("좌우: 모드 전환 / 위: 값 스크롤 / 가운데: 종료")
last_draw = 0.0

while running:
    # 화면은 0.3초마다 갱신
    if time.time() - last_draw > 0.3:
        draw(MODES[mode_idx])
        last_draw = time.time()

    for event in sense.stick.get_events():
        if event.action != "pressed":
            continue
        if event.direction == "right":
            mode_idx = (mode_idx + 1) % 3
        elif event.direction == "left":
            mode_idx = (mode_idx - 1) % 3
        elif event.direction == "up":
            value, _, _, unit = read_value(MODES[mode_idx])
            sense.show_message("%.1f%s" % (value, unit), scroll_speed=0.05,
                               text_colour=COLORS[MODES[mode_idx]])
        elif event.direction == "middle":
            running = False
    time.sleep(0.02)

sense.clear()
print("기상 스테이션 종료")
