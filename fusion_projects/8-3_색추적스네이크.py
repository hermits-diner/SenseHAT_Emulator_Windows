# -*- coding: utf-8 -*-
"""
[융합편] 8-3. 색 추적 스네이크 — 몸으로 하는 게임        난이도 ★★★★
  구성: 웹캠(색 추적) + SenseHAT LED
------------------------------------------------------------------
초록색 물체를 화면의 위/아래/왼쪽/오른쪽 가장자리로 움직이면
그 방향으로 뱀이 꺾입니다. 조이스틱 이벤트를 코드로 '주입'하는
stick._push()를 활용해, 5-2 스네이크 게임을 수정 없이 조종하는
것과 같은 원리를 배웁니다.
조작: 초록 물체 = 방향 전환  /  [q] 종료
"""
import random
import time

import cv2
import numpy as np
from sense_hat import SenseHat

CAMERA_INDEX = 0
LOWER = np.array([40, 80, 80])       # 초록 HSV 범위
UPPER = np.array([85, 255, 255])
EDGE = 0.30                          # 가장자리 30% 영역에 들어오면 방향 인식

sense = SenseHat()
DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def find_direction(frame):
    """초록 물체 위치 → 'up'/'down'/'left'/'right'/None"""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, LOWER, UPPER)
    m = cv2.moments(mask)
    if m["m00"] < 500:
        return None, None
    h, w = frame.shape[:2]
    cx, cy = m["m10"] / m["m00"], m["m01"] / m["m00"]
    nx, ny = cx / w, cy / h                    # 0~1 정규화 좌표
    nx = 1 - nx                                # 거울 반전
    if ny < EDGE:
        return "up", (int(cx), int(cy))
    if ny > 1 - EDGE:
        return "down", (int(cx), int(cy))
    if nx < EDGE:
        return "left", (int(cx), int(cy))
    if nx > 1 - EDGE:
        return "right", (int(cx), int(cy))
    return None, (int(cx), int(cy))            # 가운데 = 유지


def new_food(snake):
    while True:
        pos = (random.randint(0, 7), random.randint(0, 7))
        if pos not in snake:
            return pos


def draw(snake, food):
    sense.clear()
    for i, (x, y) in enumerate(snake):
        sense.set_pixel(x, y, (150, 255, 150) if i == 0 else (0, 255, 0))
    sense.set_pixel(food[0], food[1], 255, 0, 0)


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("카메라를 열 수 없습니다.")
        return
    print("초록 물체를 화면 가장자리로 움직여 방향 전환! [q] 종료")

    snake = [(4, 4), (3, 4), (2, 4)]
    direction = "right"
    food = new_food(snake)
    score = 0
    last_move = time.time()
    delay = 0.7

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)

        want, pos = find_direction(frame)
        if pos:
            cv2.circle(frame, pos, 15, (0, 255, 0), 3)
        if want:
            dx, dy = DIRS[want]
            cx_, cy_ = DIRS[direction]
            if (dx, dy) != (-cx_, -cy_):       # 정반대 금지
                direction = want
        cv2.putText(frame, "dir: %s  score: %d" % (direction, score),
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        # 일정 시간마다 뱀 전진
        if time.time() - last_move > delay:
            dx, dy = DIRS[direction]
            head = (snake[0][0] + dx, snake[0][1] + dy)
            if not (0 <= head[0] <= 7 and 0 <= head[1] <= 7) or head in snake:
                break                           # 게임 오버
            snake.insert(0, head)
            if head == food:
                score += 1
                food = new_food(snake)
                delay = max(0.25, delay - 0.05)
            else:
                snake.pop()
            draw(snake, food)
            last_move = time.time()

        cv2.imshow("Color Snake (q=quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("게임 오버! 점수:", score)
    sense.show_message("Score %d" % score, scroll_speed=0.05,
                       text_colour=(255, 255, 0))
    sense.clear()


if __name__ == "__main__":
    main()
