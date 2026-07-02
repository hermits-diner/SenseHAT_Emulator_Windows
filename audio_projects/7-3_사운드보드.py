# -*- coding: utf-8 -*-
"""
[음성편] 7-3. 조이스틱 사운드보드                       난이도 ★★☆☆
------------------------------------------------------------------
방향마다 다른 대사와 LED 아이콘이 나오는 사운드보드입니다.
딕셔너리로 '방향 → (대사, 글자, 색)'을 매핑하는 설계를 배웁니다.
대사를 자유롭게 바꿔 자신만의 사운드보드를 만들어 보세요.
조작: 방향키/버튼 = 재생  /  가운데(↵) = 종료
"""
from sense_hat import SenseHat
from audio_out import speak

sense = SenseHat()

# 방향 → (대사, LED 글자, 색)  ※ 대사를 바꿔 보세요!
BOARD = {
    "up":    ("정답입니다! 축하합니다!", "O", (0, 255, 0)),
    "down":  ("아쉽지만 틀렸습니다.",     "X", (255, 0, 0)),
    "left":  ("십 초 남았습니다. 서두르세요!", "!", (255, 200, 0)),
    "right": ("다음 문제로 넘어갑니다.",   ">", (0, 150, 255)),
}

print("방향키를 눌러 보세요. (가운데 = 종료)")
sense.show_letter("?", text_colour=(180, 180, 180))   # 대기 표시

while True:
    event = sense.stick.wait_for_event()
    if event.action != "pressed":
        continue
    if event.direction == "middle":
        break

    if event.direction in BOARD:
        text, letter, colour = BOARD[event.direction]
        sense.show_letter(letter, text_colour=colour)
        speak(text)
        print(event.direction, "->", text)

sense.clear()
print("사운드보드 종료")
