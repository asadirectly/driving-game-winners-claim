from __future__ import annotations

import math
import random

import pygame

import assets


class Tyke:
    def __init__(self, low_y, high_y) -> None:
        self.x = random.uniform(0, assets.SCREEN_W)
        self.y = random.uniform(low_y, high_y)
        self.target_y = self.y
        self.speed = random.uniform(40, 110)
        self.direction = random.choice([-1, 1])
        self.pause = 0.0
        self.decide_timer = random.uniform(1, 5)
        self.bounce = random.uniform(0, 6.28)


class TykeCrowd:
    def __init__(self, count: int, low_y, high_y) -> None:
        self.low_y = low_y
        self.high_y = high_y
        self.time = 0.0
        self.facing_left = assets.scale_image("little_tyke.png", 96, 96)
        self.facing_right = pygame.transform.flip(self.facing_left, True, False)
        self.tykes = []
        for i in range(count):
            self.tykes.append(Tyke(low_y, high_y))

    def update(self, dt: float) -> None:
        self.time += dt
        for tyke in self.tykes:
            self.update_tyke(tyke, dt)

    def update_tyke(self, tyke, dt: float) -> None:
        tyke.decide_timer -= dt
        if tyke.decide_timer <= 0:
            tyke.decide_timer = random.uniform(1.5, 5)
            choice = random.random()
            if choice < 0.3:
                tyke.direction *= -1
            elif choice < 0.7:
                tyke.pause = random.uniform(0.8, 2.0)
            else:
                tyke.target_y = random.uniform(self.low_y, self.high_y)

        tyke.y += (tyke.target_y - tyke.y) * min(1, dt * 0.8)
        if tyke.pause > 0:
            tyke.pause -= dt
            return
        tyke.x += tyke.direction * tyke.speed * dt
        if tyke.x < -20:
            tyke.direction = 1
        if tyke.x > assets.SCREEN_W + 20:
            tyke.direction = -1

    def draw(self, screen: pygame.Surface) -> None:
        for tyke in sorted(self.tykes, key=lambda t: t.y):
            image = self.facing_left
            if tyke.direction == 1:
                image = self.facing_right
            hop = 0
            if tyke.pause <= 0:
                hop = abs(math.sin(self.time * 9 + tyke.bounce)) * 3
            screen.blit(image, image.get_rect(center=(tyke.x, tyke.y - hop)))
