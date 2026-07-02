# -*- coding: utf-8 -*-
"""
sense_hat.py  —  윈도우용 Sense HAT 에뮬레이터
================================================
라즈베리파이OS의 Sense HAT Emulator(sense_emu)와 같은 화면 구성으로 만든
Tkinter 기반 에뮬레이터입니다.
  왼쪽   : Sense HAT 보드(LED 매트릭스) + 회전 버튼
  가운데 : Temperature / Pressure / Humidity 세로 슬라이더
  오른쪽 : Orientation(Yaw/Pitch/Roll) 슬라이더 + Joystick 버튼

    from sense_hat import SenseHat
    sense = SenseHat()
    sense.show_message("Astro Pi is awesome!!")

두 가지 사용 방법
-----------------
1) 이 파일을 학생 스크립트와 같은 폴더에 두고 평소처럼 실행
   → SenseHat() 호출 시 에뮬레이터 창이 자동으로 열립니다.
2) `python sense_hat_emulator.py` 실행
   → 코드 편집기 + Run 버튼 + 보드가 한 화면에 나옵니다.

환경변수
--------
SENSE_EMU_HEADLESS=1 : GUI 없이 로직만 (자동 채점/테스트용)
SENSE_EMU_EMBEDDED=1 : GUI 스레드를 만들지 않음 (sense_hat_emulator.py 내부용)
"""

import math
import os
import queue
import threading
import time
from collections import namedtuple

__version__ = "3.0.0"

# ---------------------------------------------------------------------------
# 조이스틱 상수 (실제 sense_hat 라이브러리와 동일)
# ---------------------------------------------------------------------------
DIRECTION_UP = "up"
DIRECTION_DOWN = "down"
DIRECTION_LEFT = "left"
DIRECTION_RIGHT = "right"
DIRECTION_MIDDLE = "middle"

ACTION_PRESSED = "pressed"
ACTION_RELEASED = "released"
ACTION_HELD = "held"

InputEvent = namedtuple("InputEvent", ("timestamp", "direction", "action"))

# ---------------------------------------------------------------------------
# 5x7 픽셀 폰트 (column-major, bit0 = 맨 위 행)
# ---------------------------------------------------------------------------
_FONT = {
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00), '!': (0x00, 0x00, 0x5F, 0x00, 0x00),
    '"': (0x00, 0x07, 0x00, 0x07, 0x00), '#': (0x14, 0x7F, 0x14, 0x7F, 0x14),
    '$': (0x24, 0x2A, 0x7F, 0x2A, 0x12), '%': (0x23, 0x13, 0x08, 0x64, 0x62),
    '&': (0x36, 0x49, 0x55, 0x22, 0x50), "'": (0x00, 0x05, 0x03, 0x00, 0x00),
    '(': (0x00, 0x1C, 0x22, 0x41, 0x00), ')': (0x00, 0x41, 0x22, 0x1C, 0x00),
    '*': (0x08, 0x2A, 0x1C, 0x2A, 0x08), '+': (0x08, 0x08, 0x3E, 0x08, 0x08),
    ',': (0x00, 0x50, 0x30, 0x00, 0x00), '-': (0x08, 0x08, 0x08, 0x08, 0x08),
    '.': (0x00, 0x60, 0x60, 0x00, 0x00), '/': (0x20, 0x10, 0x08, 0x04, 0x02),
    '0': (0x3E, 0x51, 0x49, 0x45, 0x3E), '1': (0x00, 0x42, 0x7F, 0x40, 0x00),
    '2': (0x42, 0x61, 0x51, 0x49, 0x46), '3': (0x21, 0x41, 0x45, 0x4B, 0x31),
    '4': (0x18, 0x14, 0x12, 0x7F, 0x10), '5': (0x27, 0x45, 0x45, 0x45, 0x39),
    '6': (0x3C, 0x4A, 0x49, 0x49, 0x30), '7': (0x01, 0x71, 0x09, 0x05, 0x03),
    '8': (0x36, 0x49, 0x49, 0x49, 0x36), '9': (0x06, 0x49, 0x49, 0x29, 0x1E),
    ':': (0x00, 0x36, 0x36, 0x00, 0x00), ';': (0x00, 0x56, 0x36, 0x00, 0x00),
    '<': (0x00, 0x08, 0x14, 0x22, 0x41), '=': (0x14, 0x14, 0x14, 0x14, 0x14),
    '>': (0x41, 0x22, 0x14, 0x08, 0x00), '?': (0x02, 0x01, 0x51, 0x09, 0x06),
    '@': (0x32, 0x49, 0x79, 0x41, 0x3E), 'A': (0x7E, 0x11, 0x11, 0x11, 0x7E),
    'B': (0x7F, 0x49, 0x49, 0x49, 0x36), 'C': (0x3E, 0x41, 0x41, 0x41, 0x22),
    'D': (0x7F, 0x41, 0x41, 0x22, 0x1C), 'E': (0x7F, 0x49, 0x49, 0x49, 0x41),
    'F': (0x7F, 0x09, 0x09, 0x01, 0x01), 'G': (0x3E, 0x41, 0x41, 0x51, 0x32),
    'H': (0x7F, 0x08, 0x08, 0x08, 0x7F), 'I': (0x00, 0x41, 0x7F, 0x41, 0x00),
    'J': (0x20, 0x40, 0x41, 0x3F, 0x01), 'K': (0x7F, 0x08, 0x14, 0x22, 0x41),
    'L': (0x7F, 0x40, 0x40, 0x40, 0x40), 'M': (0x7F, 0x02, 0x04, 0x02, 0x7F),
    'N': (0x7F, 0x04, 0x08, 0x10, 0x7F), 'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
    'P': (0x7F, 0x09, 0x09, 0x09, 0x06), 'Q': (0x3E, 0x41, 0x51, 0x21, 0x5E),
    'R': (0x7F, 0x09, 0x19, 0x29, 0x46), 'S': (0x46, 0x49, 0x49, 0x49, 0x31),
    'T': (0x01, 0x01, 0x7F, 0x01, 0x01), 'U': (0x3F, 0x40, 0x40, 0x40, 0x3F),
    'V': (0x1F, 0x20, 0x40, 0x20, 0x1F), 'W': (0x7F, 0x20, 0x18, 0x20, 0x7F),
    'X': (0x63, 0x14, 0x08, 0x14, 0x63), 'Y': (0x03, 0x04, 0x78, 0x04, 0x03),
    'Z': (0x61, 0x51, 0x49, 0x45, 0x43), '[': (0x00, 0x00, 0x7F, 0x41, 0x41),
    '\\': (0x02, 0x04, 0x08, 0x10, 0x20), ']': (0x41, 0x41, 0x7F, 0x00, 0x00),
    '^': (0x04, 0x02, 0x01, 0x02, 0x04), '_': (0x40, 0x40, 0x40, 0x40, 0x40),
    '`': (0x00, 0x01, 0x02, 0x04, 0x00), 'a': (0x20, 0x54, 0x54, 0x54, 0x78),
    'b': (0x7F, 0x48, 0x44, 0x44, 0x38), 'c': (0x38, 0x44, 0x44, 0x44, 0x20),
    'd': (0x38, 0x44, 0x44, 0x48, 0x7F), 'e': (0x38, 0x54, 0x54, 0x54, 0x18),
    'f': (0x08, 0x7E, 0x09, 0x01, 0x02), 'g': (0x08, 0x14, 0x54, 0x54, 0x3C),
    'h': (0x7F, 0x08, 0x04, 0x04, 0x78), 'i': (0x00, 0x44, 0x7D, 0x40, 0x00),
    'j': (0x20, 0x40, 0x44, 0x3D, 0x00), 'k': (0x00, 0x7F, 0x10, 0x28, 0x44),
    'l': (0x00, 0x41, 0x7F, 0x40, 0x00), 'm': (0x7C, 0x04, 0x18, 0x04, 0x78),
    'n': (0x7C, 0x08, 0x04, 0x04, 0x78), 'o': (0x38, 0x44, 0x44, 0x44, 0x38),
    'p': (0x7C, 0x14, 0x14, 0x14, 0x08), 'q': (0x08, 0x14, 0x14, 0x18, 0x7C),
    'r': (0x7C, 0x08, 0x04, 0x04, 0x08), 's': (0x48, 0x54, 0x54, 0x54, 0x20),
    't': (0x04, 0x3F, 0x44, 0x40, 0x20), 'u': (0x3C, 0x40, 0x40, 0x20, 0x7C),
    'v': (0x1C, 0x20, 0x40, 0x20, 0x1C), 'w': (0x3C, 0x40, 0x30, 0x40, 0x3C),
    'x': (0x44, 0x28, 0x10, 0x28, 0x44), 'y': (0x0C, 0x50, 0x50, 0x50, 0x3C),
    'z': (0x44, 0x64, 0x54, 0x4C, 0x44), '{': (0x00, 0x08, 0x36, 0x41, 0x00),
    '|': (0x00, 0x00, 0x7F, 0x00, 0x00), '}': (0x00, 0x41, 0x36, 0x08, 0x00),
    '~': (0x08, 0x08, 0x2A, 0x1C, 0x08),
}


def _char_columns(ch):
    return _FONT.get(ch, _FONT['?'])


# ---------------------------------------------------------------------------
# 공유 상태 (학생 코드 스레드 <-> GUI 스레드)
# ---------------------------------------------------------------------------
class _SharedState(object):
    def __init__(self):
        self.lock = threading.RLock()
        self.pixels = [[0, 0, 0] for _ in range(64)]
        self.rotation = 0            # 코드에서 set_rotation 한 값
        self.low_light = False
        self.dirty = True
        self.temperature = 25.0      # °C   (sense_emu 기본값과 동일)
        self.humidity = 50.0         # %
        self.pressure = 1013.0       # mbar(hPa)
        self.yaw = 0.0               # 도
        self.pitch = 0.0
        self.roll = 0.0
        self.closed = False


# ---------------------------------------------------------------------------
# 조이스틱
# ---------------------------------------------------------------------------
class SenseStick(object):
    """실제 sense_hat.SenseStick 과 같은 방식으로 동작하는 조이스틱 객체"""

    def __init__(self):
        self._event_queue = queue.Queue()
        self._callback_queue = queue.Queue()
        self._callbacks = {}
        self._any_callback = None
        self._dispatcher = threading.Thread(
            target=self._dispatch_loop, name="SenseStickDispatcher", daemon=True)
        self._dispatcher.start()

    def _push(self, direction, action):
        event = InputEvent(time.time(), direction, action)
        self._event_queue.put(event)
        self._callback_queue.put(event)

    def _dispatch_loop(self):
        while True:
            event = self._callback_queue.get()
            cb = self._callbacks.get(event.direction)
            for fn in (cb, self._any_callback):
                if fn is None:
                    continue
                try:
                    try:
                        fn(event)
                    except TypeError:
                        fn()
                except Exception as exc:
                    print("SenseStick callback error:", exc)

    def get_events(self):
        events = []
        while True:
            try:
                events.append(self._event_queue.get_nowait())
            except queue.Empty:
                break
        return events

    def wait_for_event(self, emptybuffer=False):
        if emptybuffer:
            self.get_events()
        return self._event_queue.get()

    def _make_prop(direction):                     # noqa: N805
        def getter(self):
            return self._callbacks.get(direction)

        def setter(self, fn):
            if fn is None:
                self._callbacks.pop(direction, None)
            else:
                self._callbacks[direction] = fn
        return property(getter, setter)

    direction_up = _make_prop(DIRECTION_UP)
    direction_down = _make_prop(DIRECTION_DOWN)
    direction_left = _make_prop(DIRECTION_LEFT)
    direction_right = _make_prop(DIRECTION_RIGHT)
    direction_middle = _make_prop(DIRECTION_MIDDLE)
    del _make_prop

    @property
    def direction_any(self):
        return self._any_callback

    @direction_any.setter
    def direction_any(self, fn):
        self._any_callback = fn


# ---------------------------------------------------------------------------
# Sense HAT 보드 + 조작 패널 (라즈베리파이OS sense_emu 와 같은 배치)
# ---------------------------------------------------------------------------
class SenseBoardUI(object):
    """[Screen 보드+회전버튼] [세로 슬라이더 3개] [Orientation+Joystick]

    _EmulatorGUI(단독 창)와 sense_hat_emulator.py(편집기 내장) 양쪽에서 사용.
    반드시 Tk 메인루프 스레드에서 생성/사용해야 한다.
    """

    # 보드 캔버스
    CW, CH = 350, 300
    LED, GAP = 20, 3

    BG = "#f0f0f0"               # 창 배경 (밝은 회색)
    PCB = "#2e8b3d"
    PCB_DARK = "#1f6b2c"
    SILK = "#e9f5ec"
    GOLD = "#d8b23a"
    LED_OFF = "#151515"
    TXT = "#444444"
    VAL = "#a0a0a0"              # 슬라이더 값 표시(연한 회색, 원본과 동일)

    def __init__(self, tkmod, parent, state, stick):
        self.tk = tkmod
        self.state = state
        self.stick = stick
        self._held_keys = set()
        self._joy_pressed = None
        self._view_rot = 0                     # ↻/↺ 버튼으로 돌리는 보기 회전
        self._sliders = {}

        tk = self.tk
        self.frame = tk.Frame(parent, bg=self.BG)

        # ===== 헤더 행 =====
        head_font = ("Arial", 11)
        tk.Label(self.frame, text="Screen", bg=self.BG, fg=self.TXT,
                 font=head_font).grid(row=0, column=0, pady=(8, 2))

        # ===== 왼쪽: 보드 =====
        left = tk.Frame(self.frame, bg=self.BG)
        left.grid(row=1, column=0, sticky="n", padx=(12, 6))
        self.canvas = tk.Canvas(left, width=self.CW, height=self.CH,
                                bg=self.BG, highlightthickness=0)
        self.canvas.pack()
        self._draw_board()

        rot_row = tk.Frame(left, bg=self.BG)
        rot_row.pack(fill="x", pady=(6, 4))
        tk.Button(rot_row, text="↻", width=3, relief="groove",
                  command=lambda: self._rotate_view(+90)).pack(side="left", padx=(0, 4))
        tk.Button(rot_row, text="↺", width=3, relief="groove",
                  command=lambda: self._rotate_view(-90)).pack(side="left")
        self._rot_label = tk.Label(rot_row, text="0°", bg=self.BG,
                                   fg=self.TXT, font=("Arial", 10), width=6)
        self._rot_label.pack(side="left", padx=10)
        self._lowlight_label = tk.Label(rot_row, text="", bg=self.BG,
                                        fg="#b8860b", font=("Arial", 8))
        self._lowlight_label.pack(side="left")
        tk.Button(rot_row, text="⇲", width=3, relief="groove",
                  command=self._save_screenshot).pack(side="right")

        # ===== 가운데: 세로 슬라이더 3개 =====
        mid = tk.Frame(self.frame, bg=self.BG)
        mid.grid(row=0, column=1, rowspan=2, sticky="n", padx=6)
        specs = [
            ("temperature", "Temperature", "°C", -30, 105),
            ("pressure", "Pressure", "mbar", 260, 1260),
            ("humidity", "Humidity", "%", 0, 100),
        ]
        for i, (key, label, unit, lo, hi) in enumerate(specs):
            col = tk.Frame(mid, bg=self.BG)
            col.grid(row=0, column=i, padx=10)
            tk.Label(col, text=label, bg=self.BG, fg=self.TXT,
                     font=head_font).pack(pady=(8, 4))
            value_lab = tk.Label(col, text="", bg=self.BG, fg=self.VAL,
                                 font=("Arial", 10))

            def on_move(val, k=key, v=value_lab, u=unit):
                f = float(val)
                v.config(text="%.1f%s" % (f, u))
                with self.state.lock:
                    setattr(self.state, k, f)

            s = tk.Scale(col, from_=hi, to=lo, resolution=0.5,
                         orient="vertical", length=250, width=12,
                         command=on_move, showvalue=False,
                         bg=self.BG, troughcolor="#d9d9d9",
                         highlightthickness=0, sliderrelief="raised",
                         sliderlength=28)
            s.set(getattr(self.state, key))
            s.pack()
            value_lab.pack(pady=(6, 8))
            self._sliders[key] = s

        # ===== 오른쪽: Orientation + Joystick =====
        right = tk.Frame(self.frame, bg=self.BG)
        right.grid(row=0, column=2, rowspan=2, sticky="n", padx=(6, 14))
        tk.Label(right, text="Orientation", bg=self.BG, fg=self.TXT,
                 font=head_font).grid(row=0, column=0, columnspan=3,
                                      pady=(8, 6))
        for i, (key, label) in enumerate((("yaw", "Yaw"), ("pitch", "Pitch"),
                                          ("roll", "Roll"))):
            tk.Label(right, text=label, bg=self.BG, fg=self.TXT,
                     font=("Arial", 10)).grid(row=1 + i, column=0,
                                              sticky="e", padx=(0, 6))
            value_lab = tk.Label(right, text="0.0°", bg=self.BG,
                                 fg="#e8a33d", font=("Arial", 10), width=6,
                                 anchor="w")

            def on_move(val, k=key, v=value_lab):
                f = float(val)
                v.config(text="%.1f°" % f)
                with self.state.lock:
                    setattr(self.state, k, f)

            s = tk.Scale(right, from_=0, to=360, resolution=0.5,
                         orient="horizontal", length=110, width=10,
                         command=on_move, showvalue=False,
                         bg=self.BG, troughcolor="#d9d9d9",
                         highlightthickness=0, sliderlength=22)
            s.set(getattr(self.state, key))
            s.grid(row=1 + i, column=1, pady=3)
            value_lab.grid(row=1 + i, column=2, padx=(6, 0))
            self._sliders[key] = s

        # 조이스틱 버튼 패드 (↑ ← ↵ → ↓)
        pad = tk.Frame(right, bg=self.BG)
        pad.grid(row=4, column=0, columnspan=3, pady=(22, 4))
        layout = {(0, 1): ("↑", DIRECTION_UP),
                  (1, 0): ("←", DIRECTION_LEFT),
                  (1, 1): ("↵", DIRECTION_MIDDLE),
                  (1, 2): ("→", DIRECTION_RIGHT),
                  (2, 1): ("↓", DIRECTION_DOWN)}
        for (r, c), (txt, direction) in layout.items():
            b = tk.Button(pad, text=txt, width=4, height=1,
                          font=("Arial", 11), relief="raised", bd=1,
                          bg="#e4e4e4", activebackground="#d0d0d0")
            b.grid(row=r, column=c, padx=2, pady=2)
            b.bind("<ButtonPress-1>",
                   lambda e, d=direction: self._joy_button(d, ACTION_PRESSED))
            b.bind("<ButtonRelease-1>",
                   lambda e, d=direction: self._joy_button(d, ACTION_RELEASED))
        tk.Label(right, text="Joystick", bg=self.BG, fg=self.TXT,
                 font=head_font).grid(row=5, column=0, columnspan=3,
                                      pady=(6, 8))

        self._poll()

    # ------------------------------------------------------------- 보드 그리기
    def _rrect(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
               x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
               x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def _draw_board(self):
        c = self.canvas
        # PCB
        self._rrect(4, 4, 346, 296, 16, fill=self.PCB, outline=self.PCB_DARK,
                    width=2)
        # 모서리 마운팅 홀
        for hx, hy in ((22, 22), (328, 22), (22, 278), (328, 278)):
            c.create_oval(hx - 7, hy - 7, hx + 7, hy + 7,
                          fill=self.GOLD, outline="#8a7020")
            c.create_oval(hx - 4, hy - 4, hx + 4, hy + 4,
                          fill=self.BG, outline="")
        # GPIO 헤더 (위쪽 검은 띠)
        c.create_rectangle(40, 8, 310, 28, fill="#141414", outline="#000000")
        for i in range(20):
            px = 47 + i * 13.0
            for py in (13, 22):
                c.create_rectangle(px, py - 2, px + 4, py + 2,
                                   fill="#caa93a", outline="")

        # 8x8 LED 매트릭스 (PCB 위에 직접)
        led, gap = self.LED, self.GAP
        bx, by = 22, 42
        self._rects = []
        for y in range(8):
            row = []
            for x in range(8):
                x0 = bx + x * (led + gap)
                y0 = by + y * (led + gap)
                row.append(c.create_rectangle(
                    x0, y0, x0 + led, y0 + led,
                    fill=self.LED_OFF, outline="#0a0a0a"))
            self._rects.append(row)
        grid_r = bx + 8 * led + 7 * gap          # LED 오른쪽 끝 ≈ 203

        # 오른쪽 부품(칩)과 실크스크린
        c.create_rectangle(214, 55, 248, 89, fill="#181818",
                           outline="#000000")                       # LED 드라이버
        c.create_rectangle(292, 52, 316, 72, fill="#181818", outline="#000000")
        c.create_text(304, 82, text="HUMIDITY", fill=self.SILK,
                      font=("Arial", 6))
        c.create_rectangle(222, 130, 244, 152, fill="#181818", outline="#000000")
        c.create_text(233, 162, text="ACCEL/GYRO/MAG", fill=self.SILK,
                      font=("Arial", 5))
        c.create_rectangle(292, 128, 314, 150, fill="#181818", outline="#000000")
        c.create_text(303, 160, text="PRESSURE", fill=self.SILK,
                      font=("Arial", 6))

        # 라즈베리파이 로고/실크 (왼쪽 아래)
        c.create_text(60, 252, text="Raspberry Pi", fill=self.SILK,
                      font=("Arial", 9, "bold"), anchor="w")
        c.create_text(60, 266, text="Sense HAT Version 1.0", fill=self.SILK,
                      font=("Arial", 7), anchor="w")
        c.create_text(60, 278, text="(c) Raspberry Pi 2015", fill=self.SILK,
                      font=("Arial", 7), anchor="w")

        # 조이스틱 (오른쪽 아래, 은색 베이스 + 검은 노브) — 클릭 가능
        jx, jy = 292, 248
        self._joy_center = (jx, jy)
        c.create_rectangle(jx - 24, jy - 24, jx + 24, jy + 24,
                           fill="#b8b8b8", outline="#6f6f6f", width=2,
                           tags="joy")
        self._knob = c.create_oval(jx - 13, jy - 13, jx + 13, jy + 13,
                                   fill="#1d1d1d", outline="#000000",
                                   width=2, tags="joy")
        c.tag_bind("joy", "<ButtonPress-1>", self._joy_click_press)
        c.tag_bind("joy", "<ButtonRelease-1>", self._joy_click_release)

    # ------------------------------------------------------- 회전/스크린샷
    def _rotate_view(self, delta):
        self._view_rot = (self._view_rot + delta) % 360
        self._rot_label.config(text="%d°" % self._view_rot)
        with self.state.lock:
            self.state.dirty = True

    def _save_screenshot(self):
        """LED 화면을 PNG로 저장 (Pillow 필요)"""
        with self.state.lock:
            pixels = [list(p) for p in self.state.pixels]
        try:
            from PIL import Image
            img = Image.new("RGB", (8, 8))
            img.putdata([tuple(p) for p in pixels])
            img = img.resize((320, 320), Image.NEAREST)
            name = "sense_hat_screenshot_%s.png" % time.strftime("%H%M%S")
            img.save(name)
            print("LED 스크린샷 저장:", os.path.abspath(name))
        except ImportError:
            print("스크린샷 저장에는 Pillow가 필요합니다: pip install pillow")

    # ------------------------------------------------------- 조이스틱 입력
    def _joy_button(self, direction, action):
        self.stick._push(direction, action)
        self._move_knob(direction if action == ACTION_PRESSED else None)

    def _joy_direction_from(self, ex, ey):
        jx, jy = self._joy_center
        dx, dy = ex - jx, ey - jy
        if dx * dx + dy * dy <= 11 * 11:
            return DIRECTION_MIDDLE
        if abs(dx) >= abs(dy):
            return DIRECTION_RIGHT if dx > 0 else DIRECTION_LEFT
        return DIRECTION_DOWN if dy > 0 else DIRECTION_UP

    def _joy_click_press(self, event):
        d = self._joy_direction_from(event.x, event.y)
        self._joy_pressed = d
        self._move_knob(d)
        self.stick._push(d, ACTION_PRESSED)

    def _joy_click_release(self, event):
        if self._joy_pressed:
            self.stick._push(self._joy_pressed, ACTION_RELEASED)
            self._joy_pressed = None
        self._move_knob(None)

    def _move_knob(self, direction):
        jx, jy = self._joy_center
        off = {DIRECTION_UP: (0, -5), DIRECTION_DOWN: (0, 5),
               DIRECTION_LEFT: (-5, 0), DIRECTION_RIGHT: (5, 0)}
        dx, dy = off.get(direction, (0, 0))
        color = "#3d3d3d" if direction else "#1d1d1d"
        self.canvas.coords(self._knob, jx + dx - 13, jy + dy - 13,
                           jx + dx + 13, jy + dy + 13)
        self.canvas.itemconfig(self._knob, fill=color)

    # 키보드 (방향키 / Enter)
    def attach_keys(self, root, skip_widgets=()):
        keymap = {"Up": DIRECTION_UP, "Down": DIRECTION_DOWN,
                  "Left": DIRECTION_LEFT, "Right": DIRECTION_RIGHT,
                  "Return": DIRECTION_MIDDLE}
        self._skip_widgets = tuple(skip_widgets)
        for keysym, d in keymap.items():
            root.bind("<KeyPress-%s>" % keysym,
                      lambda e, dd=d: self._key_press(e, dd), add="+")
            root.bind("<KeyRelease-%s>" % keysym,
                      lambda e, dd=d: self._key_release(e, dd), add="+")

    def _key_press(self, event, direction):
        if event.widget in getattr(self, "_skip_widgets", ()):
            return
        if direction in self._held_keys:
            self.stick._push(direction, ACTION_HELD)
        else:
            self._held_keys.add(direction)
            self._move_knob(direction if direction != DIRECTION_MIDDLE else None)
            self.stick._push(direction, ACTION_PRESSED)

    def _key_release(self, event, direction):
        if event.widget in getattr(self, "_skip_widgets", ()):
            return
        self._held_keys.discard(direction)
        self._move_knob(None)
        self.stick._push(direction, ACTION_RELEASED)

    # 메뉴바 (File / Edit / Help) — 단독 창에서 사용
    def make_menu(self, root, on_quit):
        tk = self.tk
        menubar = tk.Menu(root)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="종료", command=on_quit)
        menubar.add_cascade(label="File", menu=filemenu)

        editmenu = tk.Menu(menubar, tearoff=0)

        def clear_leds():
            with self.state.lock:
                self.state.pixels = [[0, 0, 0] for _ in range(64)]
                self.state.dirty = True
        editmenu.add_command(label="LED 지우기", command=clear_leds)
        editmenu.add_command(label="LED 스크린샷 저장",
                             command=self._save_screenshot)
        menubar.add_cascade(label="Edit", menu=editmenu)

        helpmenu = tk.Menu(menubar, tearoff=0)

        def about():
            try:
                from tkinter import messagebox
                messagebox.showinfo(
                    "Sense HAT Emulator",
                    "윈도우용 Sense HAT 에뮬레이터 v%s\n\n"
                    "라즈베리파이OS의 Sense HAT Emulator와 같은 구성입니다.\n"
                    "코드는 실물 Sense HAT에서 수정 없이 동작합니다." % __version__)
            except Exception:
                pass
        helpmenu.add_command(label="정보", command=about)
        menubar.add_cascade(label="Help", menu=helpmenu)
        root.config(menu=menubar)

    # ------------------------------------------------------------- 갱신
    @staticmethod
    def _rotate_xy(x, y, rotation):
        if rotation == 90:
            return 7 - y, x
        if rotation == 180:
            return 7 - x, 7 - y
        if rotation == 270:
            return y, 7 - x
        return x, y

    def _poll(self):
        if self.state.closed:
            return
        with self.state.lock:
            dirty = self.state.dirty
            if dirty:
                pixels = [list(p) for p in self.state.pixels]
                rotation = self.state.rotation
                low = self.state.low_light
                self.state.dirty = False
        if dirty:
            total_rot = (rotation + self._view_rot) % 360
            scale = 0.45 if low else 1.0
            for y in range(8):
                for x in range(8):
                    r, g, b = pixels[y * 8 + x]
                    dx, dy = self._rotate_xy(x, y, total_rot)
                    if r < 12 and g < 12 and b < 12:
                        color = self.LED_OFF
                    else:
                        color = "#%02x%02x%02x" % (
                            int(r * scale), int(g * scale), int(b * scale))
                    self.canvas.itemconfig(self._rects[dy][dx], fill=color)
            self._lowlight_label.config(text="low_light" if low else "")
        self.frame.after(25, self._poll)


# ---------------------------------------------------------------------------
# 단독 창 GUI — SenseHat() import 만으로 열리는 창 (별도 스레드)
# ---------------------------------------------------------------------------
class _EmulatorGUI(threading.Thread):
    def __init__(self, state, stick):
        super(_EmulatorGUI, self).__init__(name="SenseHATEmulatorGUI",
                                           daemon=False)
        self.state = state
        self.stick = stick
        self.ready = threading.Event()
        self._done_notified = False

    def run(self):
        try:
            import tkinter as tk
        except Exception:
            with self.state.lock:
                self.state.closed = True
            self.ready.set()
            return

        root = tk.Tk()
        self.root = root
        root.title("Sense HAT Emulator")
        root.configure(bg=SenseBoardUI.BG)
        root.resizable(False, False)

        def on_close():
            with self.state.lock:
                self.state.closed = True
            try:
                root.destroy()
            except Exception:
                pass
        root.protocol("WM_DELETE_WINDOW", on_close)

        board = SenseBoardUI(tk, root, self.state, self.stick)
        board.frame.pack()
        board.attach_keys(root)
        board.make_menu(root, on_close)

        def watch_main():
            if self.state.closed:
                return
            if not self._done_notified and not threading.main_thread().is_alive():
                self._done_notified = True
                root.title("Sense HAT Emulator — 스크립트 종료됨 "
                           "(창을 닫으면 프로그램이 끝납니다)")
            root.after(200, watch_main)

        self.ready.set()
        watch_main()
        root.mainloop()


# ---------------------------------------------------------------------------
# SenseHat 본체 (실제 sense_hat API 호환)
# ---------------------------------------------------------------------------
class SenseHat(object):
    """윈도우용 Sense HAT 에뮬레이터 — 실제 sense_hat.SenseHat 호환"""

    _instance_lock = threading.Lock()
    _shared_gui = None
    _shared_state = None
    _shared_stick = None

    def __init__(self, imu_settings_file=None, text_assets=None):
        cls = SenseHat
        with cls._instance_lock:
            if cls._shared_state is None:
                cls._shared_state = _SharedState()
                cls._shared_stick = SenseStick()
                headless = os.environ.get("SENSE_EMU_HEADLESS", "") == "1"
                embedded = os.environ.get("SENSE_EMU_EMBEDDED", "") == "1"
                if headless:
                    cls._shared_state.closed = True
                elif not embedded:
                    cls._shared_gui = _EmulatorGUI(cls._shared_state,
                                                   cls._shared_stick)
                    cls._shared_gui.start()
                    cls._shared_gui.ready.wait(timeout=10)
        self._state = cls._shared_state
        self.stick = cls._shared_stick
        self._rotation = 0
        self._gamma = list(range(32))

    # ================================================= LED 매트릭스 =========
    @staticmethod
    def _check_xy(x, y):
        if not (0 <= x <= 7 and 0 <= y <= 7):
            raise ValueError("x와 y는 0~7 범위여야 합니다.")

    @staticmethod
    def _check_rgb(pixel):
        if len(pixel) != 3:
            raise ValueError("픽셀은 (r, g, b) 형식이어야 합니다.")
        for c in pixel:
            if not (0 <= int(c) <= 255):
                raise ValueError("R, G, B 값은 0~255 범위여야 합니다.")

    def set_pixel(self, x, y, *args):
        """set_pixel(x, y, r, g, b) 또는 set_pixel(x, y, (r, g, b))"""
        if len(args) == 1:
            pixel = args[0]
        elif len(args) == 3:
            pixel = args
        else:
            raise ValueError("set_pixel(x, y, r, g, b) 형식으로 호출하세요.")
        self._check_xy(x, y)
        self._check_rgb(pixel)
        with self._state.lock:
            self._state.pixels[y * 8 + x] = [int(c) for c in pixel]
            self._state.dirty = True

    def get_pixel(self, x, y):
        self._check_xy(x, y)
        with self._state.lock:
            return list(self._state.pixels[y * 8 + x])

    def set_pixels(self, pixel_list):
        if len(pixel_list) != 64:
            raise ValueError("픽셀 리스트에는 정확히 64개의 (r, g, b)가 필요합니다.")
        for p in pixel_list:
            self._check_rgb(p)
        with self._state.lock:
            self._state.pixels = [[int(c) for c in p] for p in pixel_list]
            self._state.dirty = True

    def get_pixels(self):
        with self._state.lock:
            return [list(p) for p in self._state.pixels]

    def clear(self, *args):
        """clear() / clear(r, g, b) / clear((r, g, b))"""
        if len(args) == 0:
            colour = (0, 0, 0)
        elif len(args) == 1:
            colour = args[0]
        elif len(args) == 3:
            colour = args
        else:
            raise ValueError("clear(), clear(r,g,b) 형식으로 호출하세요.")
        self.set_pixels([list(colour)] * 64)

    @property
    def rotation(self):
        return self._rotation

    @rotation.setter
    def rotation(self, r):
        self.set_rotation(r, True)

    def set_rotation(self, r=0, redraw=True):
        if r not in (0, 90, 180, 270):
            raise ValueError("회전 각도는 0, 90, 180, 270 중 하나여야 합니다.")
        self._rotation = r
        with self._state.lock:
            self._state.rotation = r
            if redraw:
                self._state.dirty = True

    def flip_h(self, redraw=True):
        with self._state.lock:
            px = self._state.pixels
            flipped = []
            for y in range(8):
                row = px[y * 8:(y + 1) * 8]
                flipped.extend(reversed(row))
            if redraw:
                self._state.pixels = flipped
                self._state.dirty = True
        return [list(p) for p in flipped]

    def flip_v(self, redraw=True):
        with self._state.lock:
            px = self._state.pixels
            flipped = []
            for y in range(7, -1, -1):
                flipped.extend(px[y * 8:(y + 1) * 8])
            if redraw:
                self._state.pixels = flipped
                self._state.dirty = True
        return [list(p) for p in flipped]

    @property
    def low_light(self):
        with self._state.lock:
            return self._state.low_light

    @low_light.setter
    def low_light(self, value):
        with self._state.lock:
            self._state.low_light = bool(value)
            self._state.dirty = True

    @property
    def gamma(self):
        return list(self._gamma)

    @gamma.setter
    def gamma(self, buffer):
        if len(buffer) != 32:
            raise ValueError("감마 버퍼는 32개의 값이어야 합니다.")
        self._gamma = list(buffer)

    def gamma_reset(self):
        self._gamma = list(range(32))

    # ---- 텍스트 표시 ---------------------------------------------------------
    @staticmethod
    def _text_columns(text_string):
        cols = []
        for ch in str(text_string):
            cols.extend(_char_columns(ch))
            cols.append(0x00)
        return cols

    def show_message(self, text_string, scroll_speed=0.1,
                     text_colour=(255, 255, 255), back_colour=(0, 0, 0)):
        """문자열을 오른쪽에서 왼쪽으로 스크롤 표시 (블로킹)"""
        cols = [0x00] * 8 + self._text_columns(text_string) + [0x00] * 8
        headless = os.environ.get("SENSE_EMU_HEADLESS", "") == "1"
        for offset in range(len(cols) - 7):
            if self._state.closed and not headless:
                break
            frame = []
            window = cols[offset:offset + 8]
            for y in range(8):
                for x in range(8):
                    bit = (window[x] >> y) & 1 if y < 7 else 0
                    frame.append(list(text_colour) if bit else list(back_colour))
            self.set_pixels(frame)
            time.sleep(scroll_speed)
        self.clear(back_colour)

    def show_letter(self, s, text_colour=(255, 255, 255), back_colour=(0, 0, 0)):
        if len(str(s)) != 1:
            raise ValueError("show_letter에는 한 글자만 넣을 수 있습니다.")
        glyph = _char_columns(str(s))
        frame = []
        for y in range(8):
            for x in range(8):
                if 1 <= x <= 5 and y < 7:
                    bit = (glyph[x - 1] >> y) & 1
                else:
                    bit = 0
                frame.append(list(text_colour) if bit else list(back_colour))
        self.set_pixels(frame)

    def load_image(self, file_path, redraw=True):
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("load_image를 쓰려면 'pip install pillow'가 필요합니다.")
        img = Image.open(file_path).convert("RGB").resize((8, 8))
        pixel_list = [list(p) for p in img.getdata()]
        if redraw:
            self.set_pixels(pixel_list)
        return pixel_list

    # ================================================= 환경 센서 ============
    def get_temperature(self):
        with self._state.lock:
            return float(self._state.temperature)

    def get_temperature_from_humidity(self):
        return self.get_temperature()

    def get_temperature_from_pressure(self):
        return self.get_temperature()

    @property
    def temp(self):
        return self.get_temperature()

    @property
    def temperature(self):
        return self.get_temperature()

    def get_humidity(self):
        with self._state.lock:
            return float(self._state.humidity)

    @property
    def humidity(self):
        return self.get_humidity()

    def get_pressure(self):
        with self._state.lock:
            return float(self._state.pressure)

    @property
    def pressure(self):
        return self.get_pressure()

    # ================================================= IMU =================
    def set_imu_config(self, compass_enabled=True, gyro_enabled=True,
                       accel_enabled=True):
        pass

    def _ypr(self):
        with self._state.lock:
            return (float(self._state.yaw),
                    float(self._state.pitch),
                    float(self._state.roll))

    def get_orientation_degrees(self):
        yaw, pitch, roll = self._ypr()
        return {"yaw": yaw, "pitch": pitch, "roll": roll}

    def get_orientation_radians(self):
        yaw, pitch, roll = self._ypr()
        return {"yaw": math.radians(yaw),
                "pitch": math.radians(pitch),
                "roll": math.radians(roll)}

    def get_orientation(self):
        return self.get_orientation_degrees()

    @property
    def orientation(self):
        return self.get_orientation_degrees()

    @property
    def orientation_radians(self):
        return self.get_orientation_radians()

    def get_compass(self):
        yaw, _, _ = self._ypr()
        return yaw

    @property
    def compass(self):
        return self.get_compass()

    def get_compass_raw(self):
        yaw, _, _ = self._ypr()
        rad = math.radians(yaw)
        return {"x": 33.0 * math.cos(rad), "y": 33.0 * math.sin(rad), "z": -25.0}

    @property
    def compass_raw(self):
        return self.get_compass_raw()

    def get_gyroscope(self):
        return self.get_orientation_degrees()

    @property
    def gyro(self):
        return self.get_gyroscope()

    @property
    def gyroscope(self):
        return self.get_gyroscope()

    def get_gyroscope_raw(self):
        return {"x": 0.0, "y": 0.0, "z": 0.0}

    @property
    def gyro_raw(self):
        return self.get_gyroscope_raw()

    @property
    def gyroscope_raw(self):
        return self.get_gyroscope_raw()

    def get_accelerometer(self):
        return self.get_orientation_degrees()

    @property
    def accel(self):
        return self.get_accelerometer()

    @property
    def accelerometer(self):
        return self.get_accelerometer()

    def get_accelerometer_raw(self):
        _, pitch, roll = self._ypr()
        p, r = math.radians(pitch), math.radians(roll)
        return {"x": round(math.sin(r) * math.cos(p), 4),
                "y": round(-math.sin(p), 4),
                "z": round(math.cos(p) * math.cos(r), 4)}

    @property
    def accel_raw(self):
        return self.get_accelerometer_raw()

    @property
    def accelerometer_raw(self):
        return self.get_accelerometer_raw()


SenseHatEmu = SenseHat

__all__ = ["SenseHat", "SenseStick", "InputEvent",
           "DIRECTION_UP", "DIRECTION_DOWN", "DIRECTION_LEFT",
           "DIRECTION_RIGHT", "DIRECTION_MIDDLE",
           "ACTION_PRESSED", "ACTION_RELEASED", "ACTION_HELD"]


if __name__ == "__main__":
    sense = SenseHat()
    sense.show_message("Astro Pi is awesome!!", scroll_speed=0.05,
                       text_colour=(255, 255, 0), back_colour=(0, 0, 255))
    print("온도: %.1f°C  습도: %.1f%%  기압: %.1f mbar"
          % (sense.get_temperature(), sense.get_humidity(), sense.get_pressure()))
    print("조이스틱(화면 버튼/클릭 또는 방향키/Enter)을 움직여 보세요. 창을 닫으면 종료.")
    while True:
        try:
            event = sense.stick.wait_for_event()
        except KeyboardInterrupt:
            break
        print("조이스틱:", event.direction, event.action)
