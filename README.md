# Sense HAT Emulator for Windows

라즈베리파이 **Sense HAT**을 윈도우 PC에서 시뮬레이션하는 교육용 에뮬레이터와 **32종 예제** 모음입니다.  
실물 Sense HAT API(`sense_hat` 라이브러리)와 호환되므로, 윈도우에서 작성한 코드를 **수정 없이** 라즈베리파이에 그대로 옮길 수 있습니다.

> [Trinket Sense HAT Emulator](https://trinket.io/sense-hat)처럼 코드 편집기와 보드 화면이 한 창에 나오는 **올인원 GUI**를 제공합니다.

---

## 주요 기능

| 기능 | 설명 |
|---|---|
| **8×8 LED 매트릭스** | `set_pixel`, `set_pixels`, `show_message`, `show_letter` 등 |
| **환경 센서** | 온도·습도·기압 — 슬라이더로 값 조절 가능 |
| **IMU 자세 센서** | yaw / pitch / roll — 슬라이더로 기울기 시뮬레이션 |
| **5방향 조이스틱** | 상·하·좌·우·가운데 버튼 클릭 |
| **올인원 IDE** | `sense_hat_emulator.py` — 편집 + Run ▶ + 보드 한 화면 |
| **라즈베리파이 호환** | 실물 보드와 동일한 `from sense_hat import SenseHat` 코드 |

---

## 빠른 시작

### 1. 요구 사항

- **Python 3.8 이상** (3.10~3.12 권장)
- [python.org](https://www.python.org/downloads/) 설치본 사용 권장 (Tkinter 포함)
- 추가 패키지는 예제 단계에 따라 설치

### 2. 저장소 받기

```powershell
git clone https://github.com/hermits-diner/SenseHAT_Emulator_Windows.git
cd SenseHAT_Emulator_Windows
```

Git 없이 받으려면 GitHub에서 **Code → Download ZIP** 을 사용하세요.

### 3. 환경 점검 (권장)

```powershell
python 환경점검.py
```

필요한 패키지와 카메라·TTS 등을 자동으로 점검하고, 문제가 있으면 해결 명령을 알려줍니다.

### 4. 에뮬레이터 실행

```powershell
python sense_hat_emulator.py
```

왼쪽에서 코드를 편집하고 **Run ▶** 을 누르면 오른쪽 Sense HAT 보드에 결과가 표시됩니다.

### 5. 데모 실행

```powershell
python demo.py
```

LED, 센서, 조이스틱 기능을 순서대로 시연합니다.

---

## 폴더 구조

```
SenseHAT_Emulator_Windows/
├── sense_hat.py              # Sense HAT 에뮬레이터 핵심 모듈
├── sense_hat_emulator.py     # 올인원 GUI (편집기 + 보드)
├── sense_emu.py              # 저수준 에뮬레이터 백엔드
├── demo.py                   # 기능 시연 스크립트
├── 환경점검.py                # 수업 전 PC 환경 진단 도구
│
├── examples/                 # 1~5단계 — Sense HAT 기초 (18종)
├── opencv_projects/          # 6단계 — OpenCV 웹캠 (8종)
├── audio_projects/           # 7단계 — TTS 음성 (3종)
├── fusion_projects/          # 8단계 — 융합 프로젝트 (5종)
├── tm_project/               # 9단계 — Teachable Machine + AI
│
├── 사용법_안내서.docx          # 상세 사용 설명서
├── 예제코드_모음집.docx        # 예제 해설 및 변형 과제
└── 예제_확장_로드맵.md         # 200종 커리큘럼 설계안
```

각 예제 폴더에는 `sense_hat.py` 사본이 포함되어 있어, 해당 폴더에서 바로 실행할 수 있습니다.

---

## 예제 커리큘럼 (32종)

### 1~5단계 — Sense HAT 기초 (`examples/`)

| 단계 | 예제 | 배우는 것 |
|---|---|---|
| **1. LED** | 픽셀과좌표, 글자와메시지, 픽셀아트, 회전과반전 | 좌표계, RGB, 애니메이션 |
| **2. 센서** | 센서값읽기, 온도색온도계, 습도막대그래프, 기압변화감지 | 조건문, 비율 변환, 변화량 |
| **3. 조이스틱** | 이벤트, 점움직이기, 콜백함수, 반응속도게임 | 이벤트 기반, 게임 루프 |
| **4. IMU** | 자세값읽기, 수평계구슬, 나침반 | 각도, 삼각함수 |
| **5. 종합** | 미니기상스테이션, 스네이크게임, 데이터로거 | 모드 전환, CSV 기록 |

```powershell
cd examples
python 1-1_픽셀과좌표.py
```

### 6단계 — OpenCV 웹캠 (`opencv_projects/`)

웹캠 + OpenCV로 영상 처리를 배우고, Sense HAT LED와 연동합니다.

| 예제 | 핵심 개념 |
|---|---|
| 웹캠기본, LED미러링, 밝기센서 | VideoCapture, 표본화 |
| 색추적, 움직임감지CCTV | HSV 마스크, 프레임 차분 |
| 얼굴인식, QR코드인식, 필터카메라 | Haar Cascade, QR 디코딩 |

```powershell
pip install opencv-python
cd opencv_projects
python 6-1_웹캠기본.py
```

### 7단계 — 음성/TTS (`audio_projects/`)

컴퓨터가 말하게 하는 TTS(음성 합성) 예제입니다.

```powershell
pip install pyttsx3
cd audio_projects
python 7-1_말하기기본.py
```

### 8단계 — 융합 프로젝트 (`fusion_projects/`)

웹캠 + 센서 + LED + 음성을 결합한 완성형 프로젝트입니다.

| 프로젝트 | 결합 |
|---|---|
| 말하는기상캐스터 | 센서 + LED + TTS |
| CCTV음성경고 | 웹캠 + LED + TTS |
| 색추적스네이크 | 웹캠 + 게임 |
| 얼굴출석부 | 웹캠 + CSV + TTS |
| 스마트교실 | 웹캠 + 센서 + IoT 규칙 |

### 9단계 — Teachable Machine AI (`tm_project/`)

[Teachable Machine](https://teachablemachine.withgoogle.com)으로 학습한 모델을 웹캠과 연결합니다.

```powershell
pip install opencv-python tensorflow pyttsx3
cd tm_project
python main.py
```

`model_unquant.tflite`와 `labels.txt`를 TM에서보내 이 폴더에 넣으세요.  
모델 없이 실행하면 **밝기 감지 데모**로 파이프라인을 먼저 점검할 수 있습니다.

---

## 패키지 설치 요약

| 단계 | 필요 패키지 | 설치 명령 |
|---|---|---|
| 기본 (1~5단계) | 없음 (표준 라이브러리 + Tkinter) | — |
| OpenCV (6·8단계) | numpy, opencv-python | `pip install opencv-python` |
| 음성 (7·8단계) | pyttsx3 | `pip install pyttsx3` |
| AI (9단계) | tensorflow | `pip install tensorflow` |

> **주의:** `opencv-python`과 `opencv-contrib-python`을 동시에 설치하면 충돌이 납니다.  
> `환경점검.py`가 중복 설치를 자동으로 감지합니다.

---

## 라즈베리파이로 옮기기

1. 예제 `.py` 파일만 라즈베리파이로 복사합니다.
2. **`sense_hat.py`는 복사하지 마세요** — 라즈베리파이에는 실물 라이브러리가 설치되어 있습니다.
3. OpenCV·TTS가 필요한 예제는 라즈베리파이에서 추가 설치합니다.

```bash
sudo apt install python3-sense-hat python3-opencv espeak
pip install pyttsx3
```

코드는 윈도우와 라즈베리파이에서 **동일하게** 동작합니다.

---

## 수업·특강 활용

- **정보·인공지능기초·데이터과학** 교육과정과 연계된 단계별 커리큘럼
- `사용법_안내서.docx` — 에뮬레이터 사용법 상세 안내
- `예제코드_모음집.docx` — 각 예제 해설 및 변형 과제
- `예제_확장_로드맵.md` — 향후 200종 확장 설계안 (현재 32종 완성)

### 권장 수업 흐름

```
환경점검.py → sense_hat_emulator.py 체험 → examples/ 1~5단계
    → opencv_projects/ 6단계 → audio_projects/ 7단계
    → fusion_projects/ 8단계 → tm_project/ 9단계 (팀 프로젝트)
```

---

## 문제 해결

| 증상 | 해결 |
|---|---|
| `No module named 'tkinter'` | python.org에서 Python 재설치 (tcl/tk 체크) |
| 카메라가 안 열림 | 윈도우 설정 → 개인정보 → 카메라 허용 확인 |
| 얼굴 인식 오류 | `opencv-python` 중복 설치 제거 후 재설치 |
| TTS 소리 없음 | `pip install pyttsx3` 후 PC 스피커·음량 확인 |
| tensorflow 설치 실패 | Python 3.9~3.12 사용 (3.13+ 미지원) |

자세한 진단은 `python 환경점검.py`를 실행하세요.

---

## 라이선스

교육 목적으로 자유롭게 사용·배포할 수 있습니다.  
Sense HAT은 Raspberry Pi Foundation의 상표입니다.
