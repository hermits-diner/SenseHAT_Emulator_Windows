# -*- coding: utf-8 -*-
"""
demo.py — 윈도우용 Sense HAT 에뮬레이터 기능 시연
실행: python demo.py
"""
import time
from sense_hat import SenseHat

sense = SenseHat()

RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 80, 255)
YELLOW = (255, 220, 0)
OFF = (0, 0, 0)

# 1) 스크롤 메시지
sense.show_message("Hello, Sense HAT!", scroll_speed=0.05, text_colour=GREEN)

# 2) 글자 하나 표시
for ch in "ABC":
    sense.show_letter(ch, text_colour=YELLOW)
    time.sleep(0.7)

# 3) 픽셀 아트 — 스마일
X = YELLOW
O = OFF
smile = [
    O, O, X, X, X, X, O, O,
    O, X, O, O, O, O, X, O,
    X, O, X, O, O, X, O, X,
    X, O, O, O, O, O, O, X,
    X, O, X, O, O, X, O, X,
    X, O, O, X, X, O, O, X,
    O, X, O, O, O, O, X, O,
    O, O, X, X, X, X, O, O,
]
sense.set_pixels(smile)
time.sleep(1.5)

# 4) 회전 시연
for r in (90, 180, 270, 0):
    sense.set_rotation(r)
    time.sleep(0.5)

# 5) 센서 값 읽기 (에뮬레이터 창의 슬라이더를 움직여 보세요!)
print("--- 센서 값 (슬라이더로 바꿔가며 5회 읽기) ---")
for i in range(5):
    t = sense.get_temperature()
    h = sense.get_humidity()
    p = sense.get_pressure()
    o = sense.get_orientation()
    print(f"{i+1}회: 온도 {t:.1f}°C, 습도 {h:.1f}%, 기압 {p:.1f} mbar, "
          f"yaw {o['yaw']:.0f}° pitch {o['pitch']:.0f}° roll {o['roll']:.0f}°")
    time.sleep(2)

# 6) 온도에 따라 색 바꾸기 (10초 동안)
print("--- 10초 동안: 온도 슬라이더를 움직이면 LED 색이 바뀝니다 ---")
end = time.time() + 10
while time.time() < end:
    t = sense.get_temperature()
    if t < 15:
        sense.clear(BLUE)
    elif t < 28:
        sense.clear(GREEN)
    else:
        sense.clear(RED)
    time.sleep(0.2)
sense.clear()

# 7) 조이스틱 — 방향키/Enter 또는 화면 버튼
print("--- 조이스틱으로 점을 움직여 보세요 (가운데 ● 버튼/Enter로 종료) ---")
x, y = 4, 4
sense.set_pixel(x, y, GREEN)
while True:
    event = sense.stick.wait_for_event()
    if event.action != "pressed":
        continue
    if event.direction == "middle":
        break
    sense.set_pixel(x, y, OFF)
    if event.direction == "up":
        y = max(0, y - 1)
    elif event.direction == "down":
        y = min(7, y + 1)
    elif event.direction == "left":
        x = max(0, x - 1)
    elif event.direction == "right":
        x = min(7, x + 1)
    sense.set_pixel(x, y, GREEN)

sense.show_message("Bye!", text_colour=BLUE, scroll_speed=0.05)
print("데모 종료. 에뮬레이터 창을 닫으면 프로그램이 완전히 끝납니다.")
