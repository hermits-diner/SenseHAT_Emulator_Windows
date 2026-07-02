# -*- coding: utf-8 -*-
"""
[4단계] 4-2. 수평계 (기울이면 구르는 구슬)
------------------------------------------
pitch/roll 값에 따라 구슬(점)이 기울어진 쪽으로 굴러갑니다.
실물에서는 보드를 손으로 기울이고, 에뮬레이터에서는
Pitch/Roll 슬라이더를 움직여 보세요. (30초 후 종료)

각도 해석: 0~180도는 +쪽, 180~360도는 -쪽 기울기로 봅니다.
"""
from sense_hat import SenseHat
import time

sense = SenseHat()


def tilt(angle):
    """0~360도 각도를 -1 / 0 / +1 방향으로 바꾸기"""
    if 5 < angle <= 180:        # 5도 이하는 수평으로 간주(떨림 방지)
        return 1
    if 180 < angle < 355:
        return -1
    return 0


x, y = 4, 4
end_time = time.time() + 30

while time.time() < end_time:
    o = sense.get_orientation()
    x = max(0, min(7, x + tilt(o["roll"])))    # roll  -> 좌우
    y = max(0, min(7, y + tilt(o["pitch"])))   # pitch -> 상하

    sense.clear(0, 25, 0)                      # 어두운 초록 바탕
    if x in (3, 4) and y in (3, 4):
        colour = (255, 255, 255)               # 가운데면 흰색(수평!)
    else:
        colour = (255, 60, 0)                  # 아니면 주황
    sense.set_pixel(x, y, colour)
    time.sleep(0.25)

sense.clear()
print("수평계 종료")
