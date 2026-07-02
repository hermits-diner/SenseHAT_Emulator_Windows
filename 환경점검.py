# -*- coding: utf-8 -*-
"""
환경점검.py — 특강/수업 전 PC 환경 진단 도구
=============================================
실행:  python 환경점검.py
모든 예제가 동작하는 데 필요한 요소를 하나씩 점검하고,
문제가 있으면 해결 명령을 알려줍니다. (카메라 창은 띄우지 않음)
"""
import importlib
import os
import sys

RESULTS = []


def check(name, fn, fix=""):
    """항목 점검 후 [OK]/[문제] 출력"""
    try:
        detail = fn() or ""
        RESULTS.append(True)
        print("[OK]   %-18s %s" % (name, detail))
    except Exception as exc:
        RESULTS.append(False)
        print("[문제] %-18s %s" % (name, exc))
        if fix:
            print("       └ 해결: %s" % fix)


# ── 1. 파이썬 기본 ─────────────────────────────────────────────
def c_python():
    v = sys.version_info
    if v < (3, 8):
        raise RuntimeError("파이썬 %d.%d — 3.8 이상 필요" % (v.major, v.minor))
    note = ""
    if v >= (3, 13):
        note = "(tensorflow는 3.9~3.12 권장 — TM 예제만 영향)"
    return "Python %d.%d.%d %s" % (v.major, v.minor, v.micro, note)


def c_tkinter():
    import tkinter
    return "GUI(Tkinter) 사용 가능"


def c_sense_hat():
    here = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(here, "sense_hat.py")):
        raise RuntimeError("sense_hat.py가 이 폴더에 없습니다")
    return "에뮬레이터 모듈 있음"


# ── 2. OpenCV (6·8단계) ────────────────────────────────────────
def c_numpy():
    import numpy
    return "numpy " + numpy.__version__


def c_cv2():
    import cv2
    return "OpenCV " + cv2.__version__


def c_cv2_dup():
    """opencv 계열 중복 설치 검사 (얼굴 인식 오류의 흔한 원인)"""
    try:
        from importlib.metadata import distributions
    except ImportError:
        return "검사 생략(구버전 파이썬)"
    names = sorted({d.metadata["Name"].lower() for d in distributions()
                    if (d.metadata["Name"] or "").lower().startswith("opencv")})
    if len(names) > 1:
        raise RuntimeError("중복 설치됨: %s" % ", ".join(names))
    return "중복 없음 (%s)" % (names[0] if names else "미설치")


def c_cascade():
    import cv2
    name = "haarcascade_frontalface_default.xml"
    paths = []
    if hasattr(cv2, "data"):
        paths.append(os.path.join(cv2.data.haarcascades, name))
    paths.append(os.path.join(os.path.dirname(cv2.__file__), "data", name))
    for p in paths:
        if os.path.exists(p):
            if cv2.CascadeClassifier(p).empty():
                raise RuntimeError("파일은 있으나 로드 실패: " + p)
            return "얼굴 검출 모델 내장 확인"
    raise RuntimeError("haarcascade 파일 없음 (OpenCV 재설치 필요)")


def c_camera():
    import cv2
    cap = cv2.VideoCapture(0)
    ok = cap.isOpened()
    if ok:
        ret, frame = cap.read()
        cap.release()
        if ret:
            h, w = frame.shape[:2]
            return "카메라 0번 동작 (%dx%d)" % (w, h)
        raise RuntimeError("카메라는 열리나 영상이 안 읽힘 (다른 앱이 사용 중?)")
    cap.release()
    raise RuntimeError("카메라 0번을 열 수 없음 (연결/권한 확인)")


# ── 3. 음성 (7단계) ────────────────────────────────────────────
def c_tts():
    import pyttsx3
    engine = pyttsx3.init()
    n = len(engine.getProperty("voices"))
    return "TTS 사용 가능 (목소리 %d개)" % n


# ── 4. AI (9단계, 선택) ────────────────────────────────────────
def c_tf():
    try:
        import tensorflow as tf
        return "tensorflow " + tf.__version__
    except ImportError:
        try:
            import tflite_runtime          # noqa: F401
            return "tflite-runtime 사용 가능"
        except ImportError:
            raise RuntimeError("미설치 — TM(9단계) 예제에만 필요")


print("=" * 62)
print(" Sense HAT 에뮬레이터 환경 점검")
print("=" * 62)
print("\n--- 기본 (모든 예제) ---")
check("파이썬 버전", c_python, "python.org에서 3.10~3.12 설치")
check("Tkinter", c_tkinter, "python.org 설치본 사용(설치 시 tcl/tk 체크)")
check("sense_hat.py", c_sense_hat, "이 폴더에서 실행했는지 확인")

print("\n--- OpenCV (6단계·융합편) ---")
check("numpy", c_numpy, "pip install numpy")
check("OpenCV", c_cv2, "pip install opencv-python")
check("OpenCV 중복", c_cv2_dup,
      "pip uninstall -y opencv-python opencv-contrib-python "
      "opencv-python-headless 후 pip install opencv-python")
check("얼굴 모델", c_cascade,
      "pip install opencv-python --upgrade --force-reinstall")
check("카메라", c_camera, "웹캠 연결, 윈도우 설정>개인정보>카메라 허용 확인")

print("\n--- 음성 (7단계·융합편) ---")
check("TTS(pyttsx3)", c_tts, "pip install pyttsx3")

print("\n--- AI (9단계 tm_project, 선택) ---")
check("TFLite 실행기", c_tf, "pip install tensorflow (파이: tflite-runtime)")

print("\n" + "=" * 62)
ok, total = sum(RESULTS), len(RESULTS)
if ok == total:
    print(" 결과: %d/%d 통과 — 모든 예제 실행 준비 완료!" % (ok, total))
else:
    print(" 결과: %d/%d 통과 — 위의 [문제] 항목의 해결 명령을 실행하세요."
          % (ok, total))
    print(" (AI 항목은 9단계에서만 필요하므로 급하지 않습니다)")
print("=" * 62)
