# -*- coding: utf-8 -*-
"""
[음성편] 7-1. 컴퓨터가 말하게 하기 (TTS 기본)          난이도 ★☆☆☆
------------------------------------------------------------------
TTS(Text-To-Speech, 음성 합성)의 기본을 배웁니다.
  * 윈도우: 내장 SAPI5 음성 / 라즈베리파이: espeak (설치 필요)
  * 설치: pip install pyttsx3
속도·음량을 바꿔가며 차이를 들어 보세요.
"""
import pyttsx3

engine = pyttsx3.init()

# 사용 가능한 목소리 확인
print("== 설치된 목소리 ==")
for v in engine.getProperty("voices"):
    print(" -", v.name)

# 기본 속도로 말하기
engine.say("안녕하세요. 저는 파이썬으로 말하고 있습니다.")
engine.runAndWait()                 # 말이 끝날 때까지 대기

# 속도 바꾸기 (기본 약 200)
engine.setProperty("rate", 120)     # 느리게
engine.say("천천히 말할 수도 있고,")
engine.runAndWait()

engine.setProperty("rate", 260)     # 빠르게
engine.say("빠르게 말할 수도 있습니다.")
engine.runAndWait()

# 음량 바꾸기 (0.0 ~ 1.0)
engine.setProperty("rate", 180)
engine.setProperty("volume", 0.5)
engine.say("소리 크기도 조절됩니다.")
engine.runAndWait()

print("끝!")
