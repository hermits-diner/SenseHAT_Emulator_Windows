# 웹캠 + Teachable Machine + Sense HAT + 스피커 프로젝트

라즈베리파이 프로젝트(Logitech C270 + Sense HAT + TM 모델 + 스피커)를
**윈도우에서 코드 수정 없이 시뮬레이션**하기 위한 구성입니다.

```
[C270 웹캠] → [TM 모델 분류] → [Sense HAT LED 표시] + [스피커 음성 안내]
```

| 구성 요소 | 라즈베리파이(실물) | 윈도우(시뮬레이션) |
|---|---|---|
| 카메라 | C270 (USB) | 같은 C270 또는 노트북 웹캠 |
| Sense HAT | 실물 보드 | 에뮬레이터(`sense_hat.py`) |
| TM 모델 | 같은 `.tflite` 파일 | 같은 `.tflite` 파일 |
| 스피커 | 3.5mm/HDMI + espeak | PC 스피커 + SAPI5 |

## 파일 구성

| 파일 | 역할 |
|---|---|
| `main.py` | 메인 프로그램: 카메라 → 분류 → LED → 음성 |
| `tm_classifier.py` | TM `.tflite` 모델 래퍼 (파이/윈도우 자동 전환) |
| `audio_out.py` | 음성 합성 래퍼 (`speak("문장")`) |
| `sense_hat.py` | Sense HAT 에뮬레이터 (윈도우용, 파이에서는 불필요) |
| `model_unquant.tflite`, `labels.txt` | **직접 넣어야 함** — TM에서 내보낸 모델 |

## 1. Teachable Machine 모델 준비

1. https://teachablemachine.withgoogle.com → 이미지 프로젝트 → 웹캠으로 클래스별 촬영 → 학습
2. [모델 내보내기] → **Tensorflow Lite** 탭 → **부동 소수점** → 다운로드
3. zip 안의 `model_unquant.tflite` 와 `labels.txt` 를 이 폴더에 복사

※ 모델 없이 `python main.py` 를 실행하면 '밝기 감지 데모'로 동작해
파이프라인(카메라→LED→음성)을 먼저 점검할 수 있습니다.

## 2. 윈도우에서 실행 (시뮬레이션)

```
pip install opencv-python tensorflow pyttsx3
python main.py
```
- Python 3.9~3.12 권장(윈도우 tensorflow 지원 범위)
- 에뮬레이터 창의 LED에 인식 결과(클래스 첫 글자 + 신뢰도 막대)가 표시되고
  스피커로 클래스 이름을 읽어 줍니다.
- 종료: 카메라 창에서 `q` 또는 조이스틱 가운데(↵) 버튼

## 3. 라즈베리파이로 옮기기 (실물)

```
sudo apt install python3-opencv espeak
pip install tflite-runtime pyttsx3
```
- `main.py`, `tm_classifier.py`, `audio_out.py`, 모델 2개 파일만 복사
  (`sense_hat.py`는 복사하지 않음 — 파이에는 진짜 라이브러리가 있음)
- 실행 방법 동일: `python main.py`

## 수업 활용 아이디어

- 마스크 착용 판별 → 미착용 시 빨간 X + "마스크를 착용하세요" 음성
- 재활용 분류 도우미 → 캔/페트/종이 인식 → 색+글자 표시
- 가위바위보 → 인식 결과로 LED 대전 게임
- 수어/손동작 인식 → LED 문자 출력 (인공지능기초 수행평가)

## 확장 과제

- 인식 결과를 CSV로 기록 (`examples/5-3_데이터로거.py` 참고)
- 에뮬레이터 온도 슬라이더와 결합: "덥고 + 사람 인식되면" 선풍기 안내
- 신뢰도가 낮을 때 LED에 ? 표시하고 재촬영 유도
