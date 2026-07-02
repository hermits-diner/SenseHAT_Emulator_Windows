# -*- coding: utf-8 -*-
"""
sense_emu.py — 라즈베리파이OS의 'from sense_emu import SenseHat' 코드도
수정 없이 실행되도록 하는 별칭(alias) 모듈.
"""
from sense_hat import *          # noqa: F401,F403
from sense_hat import SenseHat   # noqa: F401

sense=sense_hat.SenseHat()
sense.show_message("Hi!")