# -*- coding: utf-8 -*-
"""
[음성편] 7-2. 말하는 온도계                             난이도 ★★☆☆
------------------------------------------------------------------
센서(입력) + LED(시각 출력) + 음성(청각 출력)을 처음으로 연결합니다.
조이스틱을 누르면 해당 센서값을 읽어 주는 '말하는 계기판'입니다.
  위(↑) = 온도  /  왼쪽(←) = 습도  /  오른쪽(→) = 기압
  가운데(↵) = 종료
에뮬레이터 슬라이더로 값을 바꾼 뒤 눌러 보세요.
"""
from sense_hat import SenseHat
from audio_out import speak

sense = SenseHat()

print("조이스틱: ↑온도 ←습도 →기압 ↵종료")
sense.show_letter("?", text_colour=(0, 200, 255))

while True:
    event = sense.stick.wait_for_event()
    if event.action != "pressed":
        continue

    if event.direction == "middle":
        break

    elif event.direction == "up":
        t = sense.get_temperature()
        sense.show_letter("T", text_colour=(255, 80, 0))
        speak("현재 온도는 섭씨 %.1f도입니다." % t)
        print("온도 %.1f°C" % t)

    elif event.direction == "left":
        h = sense.get_humidity()
        sense.show_letter("H", text_colour=(0, 150, 255))
        speak("현재 습도는 %.0f퍼센트입니다." % h)
        print("습도 %.0f%%" % h)

    elif event.direction == "right":
        p = sense.get_pressure()
        sense.show_letter("P", text_colour=(200, 0, 255))
        speak("현재 기압은 %.0f헥토파스칼입니다." % p)
        print("기압 %.0f hPa" % p)

sense.clear()
speak("말하는 온도계를 종료합니다.", blocking=True)
