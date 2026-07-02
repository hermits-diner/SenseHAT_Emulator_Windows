# -*- coding: utf-8 -*-
"""
[융합편] 8-1. 말하는 기상캐스터                          난이도 ★★★☆
  구성: SenseHAT 센서 + LED + 스피커
------------------------------------------------------------------
센서 3종을 읽어 상태를 '판정'하고 LED 아이콘 + 음성 브리핑으로
알려주는 미니 기상캐스터입니다. 30초마다 자동 브리핑하며,
조이스틱 위(↑)를 누르면 즉시 브리핑합니다. 가운데(↵) = 종료.
에뮬레이터 슬라이더로 상황(폭염, 한파, 건조...)을 연출해 보세요.
"""
import time

from sense_hat import SenseHat
from audio_out import speak

sense = SenseHat()

BRIEF_INTERVAL = 30          # 자동 브리핑 간격(초)


def judge(t, h, p):
    """센서값 → (상태 문장 목록, LED 색)"""
    msgs = []
    if t >= 33:
        msgs.append("폭염 수준으로 덥습니다. 수분을 충분히 섭취하세요.")
        colour = (255, 0, 0)
    elif t <= 0:
        msgs.append("영하의 추운 날씨입니다. 따뜻하게 입으세요.")
        colour = (0, 80, 255)
    else:
        msgs.append("기온은 쾌적한 편입니다.")
        colour = (0, 200, 0)

    if h < 30:
        msgs.append("공기가 건조합니다. 가습에 신경 쓰세요.")
    elif h > 80:
        msgs.append("습도가 매우 높습니다.")

    if p < 1000:
        msgs.append("저기압이라 흐리거나 비가 올 수 있습니다.")
    elif p > 1025:
        msgs.append("고기압으로 맑은 날씨가 예상됩니다.")
    return msgs, colour


def briefing():
    t = sense.get_temperature()
    h = sense.get_humidity()
    p = sense.get_pressure()
    msgs, colour = judge(t, h, p)

    sense.clear(colour)                       # 상태색 배경
    head = "현재 기온 %.1f도, 습도 %.0f퍼센트, 기압 %.0f헥토파스칼." % (t, h, p)
    print(head, "/".join(msgs))
    speak(head)
    for m in msgs:
        speak(m)


print("30초마다 자동 브리핑 / ↑ 즉시 브리핑 / ↵ 종료")
speak("기상 캐스터를 시작합니다.")
briefing()
last = time.time()

running = True
while running:
    if time.time() - last > BRIEF_INTERVAL:
        briefing()
        last = time.time()

    for e in sense.stick.get_events():
        if e.action != "pressed":
            continue
        if e.direction == "up":
            briefing()
            last = time.time()
        elif e.direction == "middle":
            running = False
    time.sleep(0.05)

sense.clear()
speak("기상 캐스터를 종료합니다.", blocking=True)
