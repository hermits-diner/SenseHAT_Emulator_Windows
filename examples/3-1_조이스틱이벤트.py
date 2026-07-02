# -*- coding: utf-8 -*-
"""
[3단계] 3-1. 조이스틱 이벤트 살펴보기
-------------------------------------
조이스틱을 움직이면 이벤트(event)가 발생합니다.
  event.direction : "up" / "down" / "left" / "right" / "middle"
  event.action    : "pressed"(누름) / "released"(뗌) / "held"(길게 누름)
가운데(middle)를 누르면 종료합니다.
※ 에뮬레이터: 보드의 조이스틱을 마우스로 클릭하거나 방향키/Enter 사용
"""
from sense_hat import SenseHat

sense = SenseHat()

print("조이스틱을 움직여 보세요. (가운데 버튼 = 종료)")

while True:
    event = sense.stick.wait_for_event()      # 이벤트가 올 때까지 대기
    print("방향: %-6s  동작: %s" % (event.direction, event.action))

    if event.direction == "middle" and event.action == "pressed":
        break

sense.show_letter("!", text_colour=(255, 0, 0))
print("종료!")
