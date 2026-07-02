# -*- coding: utf-8 -*-
"""
sense_hat_emulator.py — Trinket 스타일 올인원 Sense HAT 에뮬레이터
==================================================================
raspberrypi.com/news/sense-hat-emulator 에 소개된 웹 에뮬레이터처럼,
왼쪽에 파이썬 코드 편집기(Run ▶ 버튼), 오른쪽에 Sense HAT 보드가
한 화면에 나오는 프로그램입니다.

실행:  python sense_hat_emulator.py
필요:  sense_hat.py (같은 폴더)
"""

import ctypes
import os
import queue
import sys
import threading
import traceback

# sense_hat 이 자체 GUI 창을 띄우지 않도록 지정 (이 앱이 보드를 직접 그림)
os.environ["SENSE_EMU_EMBEDDED"] = "1"

import tkinter as tk
from tkinter import filedialog, messagebox

import sense_hat
from sense_hat import SenseHat, SenseBoardUI

DEFAULT_CODE = '''\
from sense_hat import SenseHat

sense = SenseHat()

yellow = (255, 255, 0)
blue = (0, 0, 255)

sense.show_message("Astro Pi is awesome!!",
                   scroll_speed=0.05,
                   text_colour=yellow,
                   back_colour=blue)
'''


class _QueueWriter(object):
    """print 출력을 출력창으로 보내는 파일 객체"""

    def __init__(self, q, tag):
        self.q = q
        self.tag = tag

    def write(self, text):
        if text:
            self.q.put((self.tag, text))

    def flush(self):
        pass


class EmulatorApp(object):
    def __init__(self):
        # 공유 상태 생성 (EMBEDDED 모드 → GUI 스레드 없음)
        self.sense = SenseHat()
        self.state = SenseHat._shared_state
        self.stick = SenseHat._shared_stick

        self.worker = None
        self.out_q = queue.Queue()
        self.current_file = None

        root = tk.Tk()
        self.root = root
        root.title("Sense HAT Emulator")
        root.configure(bg="#f4f6f8")
        root.protocol("WM_DELETE_WINDOW", self._on_close)

        # ---------------- 왼쪽: 편집기 ----------------
        left = tk.Frame(root, bg="#f4f6f8")
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        toolbar = tk.Frame(left, bg="#f4f6f8")
        toolbar.pack(fill="x", pady=(0, 6))

        self.run_btn = tk.Button(toolbar, text="  Run ▶  ",
                                 font=("Arial", 11, "bold"),
                                 bg="#2e8b3d", fg="white",
                                 activebackground="#25702f",
                                 activeforeground="white",
                                 relief="flat", cursor="hand2",
                                 command=self.run_code)
        self.run_btn.pack(side="left")

        self.stop_btn = tk.Button(toolbar, text="  Stop ■  ",
                                  font=("Arial", 11, "bold"),
                                  bg="#c94f4f", fg="white",
                                  activebackground="#a63d3d",
                                  activeforeground="white",
                                  relief="flat", cursor="hand2",
                                  state="disabled", command=self.stop_code)
        self.stop_btn.pack(side="left", padx=(6, 0))

        tk.Button(toolbar, text="열기", relief="groove",
                  command=self.open_file).pack(side="right", padx=(6, 0))
        tk.Button(toolbar, text="저장", relief="groove",
                  command=self.save_file).pack(side="right")

        self.status = tk.Label(toolbar, text="준비됨", bg="#f4f6f8",
                               fg="#666666", font=("Malgun Gothic", 9))
        self.status.pack(side="right", padx=10)

        # 코드 편집기
        editor_frame = tk.Frame(left, bd=1, relief="solid",
                                highlightthickness=0)
        editor_frame.pack(fill="both", expand=True)
        self.editor = tk.Text(editor_frame, font=("Consolas", 12),
                              undo=True, wrap="none",
                              bg="#fdfdfd", fg="#1a1a1a",
                              insertbackground="#1a1a1a",
                              padx=8, pady=6)
        yscroll = tk.Scrollbar(editor_frame, command=self.editor.yview)
        self.editor.configure(yscrollcommand=yscroll.set)
        yscroll.pack(side="right", fill="y")
        self.editor.pack(side="left", fill="both", expand=True)
        self.editor.insert("1.0", DEFAULT_CODE)
        self.editor.bind("<Tab>", self._insert_spaces)

        # 출력창
        tk.Label(left, text="출력", bg="#f4f6f8", fg="#666666",
                 font=("Malgun Gothic", 9)).pack(anchor="w", pady=(8, 2))
        self.output = tk.Text(left, height=8, font=("Consolas", 10),
                              bg="#1e2228", fg="#d5dbe1", state="disabled",
                              padx=8, pady=6)
        self.output.pack(fill="x")
        self.output.tag_config("err", foreground="#ff8080")

        # ---------------- 오른쪽: Sense HAT 보드 ----------------
        right = tk.Frame(root, bg="#ffffff", bd=1, relief="solid")
        right.grid(row=0, column=1, sticky="ns", padx=(5, 10), pady=10)
        self.board = SenseBoardUI(tk, right, self.state, self.stick)
        self.board.frame.pack(padx=4, pady=4)
        # 방향키/Enter — 편집기·출력창에 커서가 있을 땐 무시
        self.board.attach_keys(root, skip_widgets=(self.editor, self.output))

        self._pump_output()

    # ------------------------------------------------------------ 편집기
    def _insert_spaces(self, event):
        self.editor.insert("insert", "    ")
        return "break"

    def open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Python 파일", "*.py"), ("모든 파일", "*.*")])
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.editor.delete("1.0", "end")
                self.editor.insert("1.0", f.read())
            self.current_file = path
            self.status.config(text=os.path.basename(path))

    def save_file(self):
        path = self.current_file or filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python 파일", "*.py")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
            self.current_file = path
            self.status.config(text="저장됨: " + os.path.basename(path))

    # ------------------------------------------------------------ 실행
    def run_code(self):
        if self.worker is not None and self.worker.is_alive():
            messagebox.showinfo("Sense HAT Emulator",
                                "코드가 이미 실행 중입니다. 먼저 Stop 하세요.")
            return
        code = self.editor.get("1.0", "end-1c")
        self._clear_output()
        self.sense.clear()
        self.sense.stick.get_events()          # 남은 조이스틱 이벤트 비우기

        self.worker = threading.Thread(target=self._exec, args=(code,),
                                       name="StudentCode", daemon=True)
        self.worker.start()
        self.run_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.status.config(text="실행 중...")
        self._watch_worker()

    def _exec(self, code):
        g = {"__name__": "__main__", "__file__": "student_code.py"}
        old_out, old_err = sys.stdout, sys.stderr
        sys.stdout = _QueueWriter(self.out_q, "out")
        sys.stderr = _QueueWriter(self.out_q, "err")
        try:
            exec(compile(code, "student_code.py", "exec"), g)
        except (SystemExit, KeyboardInterrupt):
            self.out_q.put(("err", "\n[중지됨]\n"))
        except Exception:
            self.out_q.put(("err", traceback.format_exc()))
        finally:
            sys.stdout, sys.stderr = old_out, old_err

    def stop_code(self):
        if self.worker is None or not self.worker.is_alive():
            return
        # 실행 중인 스레드에 SystemExit 예외를 주입해 정지
        tid = ctypes.c_long(self.worker.ident)
        ctypes.pythonapi.PyThreadState_SetAsyncExc(
            tid, ctypes.py_object(SystemExit))

    def _watch_worker(self):
        if self.worker is not None and self.worker.is_alive():
            self.root.after(150, self._watch_worker)
        else:
            self.run_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.status.config(text="준비됨")

    # ------------------------------------------------------------ 출력창
    def _clear_output(self):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.config(state="disabled")

    def _pump_output(self):
        try:
            while True:
                tag, text = self.out_q.get_nowait()
                self.output.config(state="normal")
                self.output.insert("end", text,
                                   ("err",) if tag == "err" else ())
                self.output.see("end")
                self.output.config(state="disabled")
        except queue.Empty:
            pass
        self.root.after(60, self._pump_output)

    # ------------------------------------------------------------ 종료
    def _on_close(self):
        with self.state.lock:
            self.state.closed = True
        try:
            self.root.destroy()
        finally:
            os._exit(0)      # 실행 중인 학생 코드 스레드까지 함께 종료

    def mainloop(self):
        self.root.mainloop()


if __name__ == "__main__":
    EmulatorApp().mainloop()
