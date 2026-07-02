# -*- coding: utf-8 -*-
"""
audio_out.py — 스피커 출력(음성 합성) 래퍼
==========================================
pyttsx3 하나로 두 환경 모두 지원합니다.
  * 윈도우       : SAPI5 음성 (기본 내장, 한국어 음성 포함)
  * 라즈베리파이 : espeak (sudo apt install espeak)
설치: pip install pyttsx3
pyttsx3가 없으면 소리 대신 콘솔 출력으로 대체되어 코드가 멈추지 않습니다.
"""

import threading

try:
    import pyttsx3
    _engine = pyttsx3.init()
    _engine.setProperty("rate", 170)          # 말하기 속도
    _available = True
except Exception:
    _engine = None
    _available = False

_lock = threading.Lock()


def speak(text, blocking=False):
    """문장을 소리내어 읽기. blocking=False면 재생 중에도 코드 계속 진행"""
    if not _available:
        print("[SPEAK]", text)
        return

    def _run():
        with _lock:                            # 동시 재생 방지
            _engine.say(text)
            _engine.runAndWait()

    if blocking:
        _run()
    else:
        threading.Thread(target=_run, daemon=True).start()


def beep():
    """짧은 알림음 (윈도우 전용, 다른 OS에서는 무시)"""
    try:
        import winsound
        winsound.Beep(880, 150)
    except Exception:
        pass


if __name__ == "__main__":
    print("TTS 사용 가능:", _available)
    speak("Sense HAT 시뮬레이션 프로젝트에 오신 것을 환영합니다.", blocking=True)
