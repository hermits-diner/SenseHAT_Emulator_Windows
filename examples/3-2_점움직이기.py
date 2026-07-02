# -*- coding: utf-8 -*-
"""
[3단계] 3-2. 조이스틱으로 점 움직이기
-------------------------------------
게임의 기본: 위치 변수(x, y)를 이벤트로 바꾸고 다시 그립니다.
max()/min()으로 화면 밖으로 나가지 않게 막습니다. (가운데 버튼 = 종료)
"""
from sense_hat import SenseHat

sense = SenseHat()

x, y = 4, 4                             # 시작 위치
sense.set_pixel(x, y, 0, 255, 0)

while True:
    event = sense.stick.wait_for_event()
    if event.action != "pressed":       # 누를 때만 반응
        continue
    if event.direction == "middle":
        break

    sense.set_pixel(x, y, 0, 0, 0)      # 이전 위치 지우기

    if event.direction == "up":
        y = max(0, y - 1)               # 0보다 작아지지 않게
    elif event.direction == "down":
        y = min(7, y + 1)               # 7보다 커지지 않게
    elif event.direction == "left":
        x = max(0, x - 1)
    elif event.direction == "right":
        x = min(7, x + 1)

    sense.set_pixel(x, y, 0, 255, 0)    # 새 위치 그리기

sense.clear()
print("종료!")
