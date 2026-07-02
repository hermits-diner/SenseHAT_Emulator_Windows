# -*- coding: utf-8 -*-
"""
[5단계] 5-2. 스네이크 게임 (종합 프로젝트)
------------------------------------------
고전 게임 '스네이크'입니다. 리스트로 뱀의 몸을 관리합니다.
  - 조이스틱(또는 방향키)으로 방향 전환
  - 빨간 먹이를 먹으면 몸이 길어지고 점점 빨라짐
  - 벽이나 자기 몸에 부딪히면 게임 오버
"""
from sense_hat import SenseHat
import random
import time

sense = SenseHat()

SNAKE = (0, 255, 0)
HEAD = (150, 255, 150)
FOOD = (255, 0, 0)

# 방향: (dx, dy)
DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def new_food(snake):
    """뱀과 겹치지 않는 곳에 먹이 놓기"""
    while True:
        pos = (random.randint(0, 7), random.randint(0, 7))
        if pos not in snake:
            return pos


def draw(snake, food):
    sense.clear()
    for i, (x, y) in enumerate(snake):
        sense.set_pixel(x, y, HEAD if i == 0 else SNAKE)
    sense.set_pixel(food[0], food[1], FOOD)


snake = [(4, 4), (3, 4), (2, 4)]      # 머리가 리스트의 맨 앞
direction = "right"
food = new_food(snake)
delay = 0.6                           # 한 칸 이동 시간(작을수록 빠름)
score = 0

print("조이스틱으로 방향을 바꾸세요!")
draw(snake, food)

while True:
    # 이동 대기 중에도 조이스틱 입력 받기
    t0 = time.time()
    while time.time() - t0 < delay:
        for e in sense.stick.get_events():
            if e.action == "pressed" and e.direction in DIRS:
                dx, dy = DIRS[e.direction]
                cx, cy = DIRS[direction]
                if (dx, dy) != (-cx, -cy):     # 정반대로는 못 꺾음
                    direction = e.direction
        time.sleep(0.01)

    # 머리를 한 칸 전진
    dx, dy = DIRS[direction]
    head = (snake[0][0] + dx, snake[0][1] + dy)

    # 충돌 검사: 벽 또는 자기 몸
    if not (0 <= head[0] <= 7 and 0 <= head[1] <= 7) or head in snake:
        break

    snake.insert(0, head)             # 새 머리 추가
    if head == food:                  # 먹이를 먹으면
        score += 1
        food = new_food(snake)
        delay = max(0.15, delay - 0.05)   # 점점 빨라짐
    else:
        snake.pop()                   # 안 먹었으면 꼬리 제거(길이 유지)

    draw(snake, food)

print("게임 오버! 점수:", score)
sense.show_message("Score %d" % score, scroll_speed=0.05,
                   text_colour=(255, 255, 0))
sense.clear()
