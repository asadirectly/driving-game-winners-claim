from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import pygame

import assets

if TYPE_CHECKING:
    from game import Player

FIELD_W = 576
FIELD_H = 672

BEAM_SPREAD = 0.3
BEAM_LENGTH = 1100


def distance_to_segment(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    seg_x = x2 - x1
    seg_y = y2 - y1
    length_squared = seg_x * seg_x + seg_y * seg_y
    if length_squared == 0:
        return math.hypot(px - x1, py - y1)
    t = ((px - x1) * seg_x + (py - y1) * seg_y) / length_squared
    t = max(0, min(1, t))
    return math.hypot(px - (x1 + seg_x * t), py - (y1 + seg_y * t))


class Bullet:
    def __init__(
        self, kind: str, x: float, y: float, vx: float, vy: float, image: pygame.Surface, radius: float
    ) -> None:
        self.kind = kind
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.image = image
        self.radius = radius
        self.angle = 0.0
        self.turn_speed = 0.0
        self.alive = True

    def launch(self, target_x: float, target_y: float, speed: float) -> None:
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)
        if distance == 0:
            distance = 1
        self.vx = dx / distance * speed
        self.vy = dy / distance * speed
        self.turn_speed = speed * 2.5

    def update(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += self.turn_speed * dt
        if self.y > FIELD_H + 80 or self.x < -80 or self.x > FIELD_W + 80 or self.y < -200:
            self.alive = False

    def touches(self, x: float, y: float, radius: float) -> bool:
        return math.hypot(self.x - x, self.y - y) < self.radius + radius

    def draw(self, surface: pygame.Surface) -> None:
        image = self.image
        if self.turn_speed != 0:
            image = pygame.transform.rotate(self.image, -self.angle)
        surface.blit(image, image.get_rect(center=(self.x, self.y)))


PICKUP_IMAGES = {"gas": "gas_canister.png", "beans": "beans_can.png"}


class Pickup:
    def __init__(self, x: float, y: float, kind: str = "gas") -> None:
        self.x = x
        self.y = y
        self.kind = kind
        self.time = 0.0
        self.image = assets.scale_image(PICKUP_IMAGES[kind], 40, 40)
        self.alive = True

    def update(self, dt: float) -> None:
        self.time += dt
        self.y += 140 * dt
        if self.y > FIELD_H + 40:
            self.alive = False

    def touches(self, x: float, y: float, radius: float) -> bool:
        return math.hypot(self.x - x, self.y - y) < 22 + radius

    def draw(self, surface: pygame.Surface) -> None:
        bob = math.sin(self.time * 5) * 6
        surface.blit(self.image, self.image.get_rect(center=(self.x + bob, self.y)))


class Beam:
    def __init__(
        self, x: float, y: float, angle: float, warn_time: float, fire_time: float, sweep: float = 0.0
    ) -> None:
        self.x = x
        self.y = y
        self.angle = angle
        self.warn_time = warn_time
        self.fire_time = fire_time
        self.sweep = sweep
        self.time = 0.0
        self.alive = True
        self.played = False

    def firing(self) -> bool:
        return self.time >= self.warn_time

    def update(self, dt: float) -> None:
        self.time += dt
        if self.firing():
            if not self.played:
                self.played = True
                assets.play_sound("beam")
            self.angle += self.sweep * dt
        if self.time > self.warn_time + self.fire_time:
            self.alive = False

    def hits(self, px: float, py: float, radius: float) -> bool:
        if not self.firing():
            return False
        dx = px - self.x
        dy = py - self.y
        along = dx * math.cos(self.angle) + dy * math.sin(self.angle)
        if along < 0:
            return False
        across = abs(-dx * math.sin(self.angle) + dy * math.cos(self.angle))
        half_width = (12 + along * BEAM_SPREAD) / 2
        return across < half_width + radius

    def draw(self, surface: pygame.Surface) -> None:
        dir_x = math.cos(self.angle)
        dir_y = math.sin(self.angle)
        side_x = -dir_y
        side_y = dir_x
        if not self.firing():
            if int(self.time * 14) % 2 == 0:
                end = (self.x + dir_x * BEAM_LENGTH, self.y + dir_y * BEAM_LENGTH)
                pygame.draw.line(surface, (255, 240, 120, 170), (self.x, self.y), end, 2)
            return
        far_half = (12 + BEAM_LENGTH * BEAM_SPREAD) / 2
        end_x = self.x + dir_x * BEAM_LENGTH
        end_y = self.y + dir_y * BEAM_LENGTH
        outer = [
            (self.x + side_x * 6, self.y + side_y * 6),
            (end_x + side_x * far_half, end_y + side_y * far_half),
            (end_x - side_x * far_half, end_y - side_y * far_half),
            (self.x - side_x * 6, self.y - side_y * 6),
        ]
        inner = [
            (self.x + side_x * 3, self.y + side_y * 3),
            (end_x + side_x * far_half * 0.45, end_y + side_y * far_half * 0.45),
            (end_x - side_x * far_half * 0.45, end_y - side_y * far_half * 0.45),
            (self.x - side_x * 3, self.y - side_y * 3),
        ]
        pygame.draw.polygon(surface, (255, 235, 120, 120), outer)
        pygame.draw.polygon(surface, (255, 255, 225, 175), inner)


class Zap:
    def __init__(self, x1: float, y1: float, x2: float, y2: float, warn_time=0.8, zap_time=0.35) -> None:
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.warn_time = warn_time
        self.zap_time = zap_time
        self.time = 0.0
        self.alive = True
        self.played = False

    def firing(self) -> bool:
        return self.time >= self.warn_time

    def update(self, dt: float) -> None:
        self.time += dt
        if self.firing() and not self.played:
            self.played = True
            assets.play_sound("zap")
        if self.time > self.warn_time + self.zap_time:
            self.alive = False

    def hits(self, px: float, py: float, radius: float) -> bool:
        if not self.firing():
            return False
        return distance_to_segment(px, py, self.x1, self.y1, self.x2, self.y2) < 10 + radius

    def draw(self, surface: pygame.Surface) -> None:
        if not self.firing():
            if int(self.time * 12) % 2 == 0:
                pygame.draw.line(surface, (120, 220, 255, 170), (self.x1, self.y1), (self.x2, self.y2), 2)
            return
        jitter = random.Random(int(self.time * 40))
        length = math.hypot(self.x2 - self.x1, self.y2 - self.y1)
        dir_x = (self.x2 - self.x1) / length
        dir_y = (self.y2 - self.y1) / length
        points = []
        pieces = int(length / 28)
        for i in range(pieces + 1):
            along = length * i / pieces
            offset = jitter.uniform(-14, 14)
            if i == 0 or i == pieces:
                offset = 0
            points.append(
                (self.x1 + dir_x * along - dir_y * offset, self.y1 + dir_y * along + dir_x * offset)
            )
        pygame.draw.lines(surface, (90, 200, 255, 200), False, points, 9)
        pygame.draw.lines(surface, (255, 255, 160, 255), False, points, 4)


class Needle:
    def __init__(
        self, x: float, y: float, length, start_angle, end_angle, warn_time, sweep_time, deadly=False
    ) -> None:
        self.x = x
        self.y = y
        self.length = length
        self.start_angle = start_angle
        self.end_angle = end_angle
        self.warn_time = warn_time
        self.sweep_time = sweep_time
        self.deadly = deadly
        self.time = 0.0
        self.alive = True
        self.played = False

    def sweeping(self) -> bool:
        return self.time >= self.warn_time

    def current_angle(self) -> float:
        if not self.sweeping():
            return self.start_angle
        progress = (self.time - self.warn_time) / self.sweep_time
        if self.deadly:
            return self.start_angle + 360 * progress
        progress = min(1.0, progress)
        return self.start_angle + (self.end_angle - self.start_angle) * progress

    def update(self, dt: float) -> None:
        self.time += dt
        if self.sweeping() and not self.played:
            self.played = True
            assets.play_sound("swipe")
        if self.time > self.warn_time + self.sweep_time and not self.deadly:
            self.alive = False

    def tip(self) -> tuple[float, float]:
        angle = math.radians(self.current_angle())
        return self.x + math.cos(angle) * self.length, self.y + math.sin(angle) * self.length

    def hits(self, px: float, py: float, radius: float) -> bool:
        if not self.sweeping():
            return False
        tip_x, tip_y = self.tip()
        return distance_to_segment(px, py, self.x, self.y, tip_x, tip_y) < 9 + radius

    def draw(self, surface: pygame.Surface) -> None:
        tip_x, tip_y = self.tip()
        pulse = int(self.time * 10) % 2 == 0
        if not self.sweeping():
            pygame.draw.circle(surface, (255, 60, 60, 70), (self.x, self.y), int(self.length), 3)
            if pulse:
                pygame.draw.line(surface, (255, 90, 90, 140), (self.x, self.y), (tip_x, tip_y), 3)
            return
        pygame.draw.circle(surface, (255, 60, 60, 60), (self.x, self.y), int(self.length), 3)
        angle = math.radians(self.current_angle())
        side_x = -math.sin(angle)
        side_y = math.cos(angle)
        body = [
            (self.x + side_x * 11, self.y + side_y * 11),
            (tip_x, tip_y),
            (self.x - side_x * 11, self.y - side_y * 11),
        ]
        pygame.draw.polygon(surface, (235, 40, 40, 235), body)
        pygame.draw.line(surface, (255, 190, 190, 255), (self.x, self.y), (tip_x, tip_y), 2)
        pygame.draw.circle(surface, (50, 50, 55, 255), (self.x, self.y), 16)
        pygame.draw.circle(surface, (235, 40, 40, 255), (self.x, self.y), 9)


class Flash:
    def __init__(self, rects, color: tuple[int, ...], warn_time=0.95, flash_time=0.45) -> None:
        self.rects = []
        for rect in rects:
            self.rects.append(pygame.Rect(rect))
        self.color = color
        self.warn_time = warn_time
        self.flash_time = flash_time
        self.time = 0.0
        self.alive = True
        self.played = False

    def firing(self) -> bool:
        return self.time >= self.warn_time

    def update(self, dt: float) -> None:
        self.time += dt
        if self.firing() and not self.played:
            self.played = True
            assets.play_sound("siren")
        if self.time > self.warn_time + self.flash_time:
            self.alive = False

    def hits(self, px: float, py: float, radius: float) -> bool:
        if not self.firing():
            return False
        for rect in self.rects:
            if rect.inflate(radius * 2, radius * 2).collidepoint(px, py):
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        red, green, blue = self.color
        for rect in self.rects:
            if self.firing():
                pygame.draw.rect(surface, (red, green, blue, 175), rect)
            else:
                blink = 40 + 30 * (int(self.time * 12) % 2)
                pygame.draw.rect(surface, (red, green, blue, blink), rect)
                pygame.draw.rect(surface, (red, green, blue, 200), rect, 4)


class Shockwave:
    def __init__(
        self, x: float, y: float, gap_angle: float, gap_width: float = 0.9, speed: float = 230
    ) -> None:
        self.x = x
        self.y = y
        self.gap_angle = gap_angle
        self.gap_width = gap_width
        self.speed = speed
        self.radius = 20.0
        self.thickness = 14
        self.alive = True

    def update(self, dt: float) -> None:
        self.radius += self.speed * dt
        farthest = max(math.hypot(self.x - cx, self.y - cy) for cx in (0, FIELD_W) for cy in (0, FIELD_H))
        if self.radius > farthest + 80:
            self.alive = False

    def in_gap(self, angle: float) -> bool:
        difference = (angle - self.gap_angle + math.pi) % (2 * math.pi) - math.pi
        return abs(difference) < self.gap_width / 2

    def hits(self, px: float, py: float, radius: float) -> bool:
        if abs(math.hypot(px - self.x, py - self.y) - self.radius) > self.thickness / 2 + radius:
            return False
        return not self.in_gap(math.atan2(py - self.y, px - self.x))

    def band(self, surface: pygame.Surface, color: tuple[int, ...], inner: float, outer: float) -> None:
        if inner < 1:
            return
        start = self.gap_angle + self.gap_width / 2
        sweep = 2 * math.pi - self.gap_width
        steps = max(16, int(outer * sweep / 14))
        run = []
        for i in range(steps + 2):
            angle = start + sweep * min(i, steps) / steps
            cos, sin = math.cos(angle), math.sin(angle)
            px, py = self.x + cos * outer, self.y + sin * outer
            visible = -60 <= px <= FIELD_W + 60 and -60 <= py <= FIELD_H + 60 and i <= steps
            if visible:
                run.append((cos, sin))
            if (not visible or i == steps) and len(run) > 1:
                points = [(self.x + c * outer, self.y + s * outer) for c, s in run]
                points += [(self.x + c * inner, self.y + s * inner) for c, s in reversed(run)]
                pygame.draw.polygon(surface, color, points)
            if not visible:
                run = []

    def draw(self, surface: pygame.Surface) -> None:
        half = self.thickness / 2
        self.band(surface, (255, 150, 50, 40), self.radius - half - 34, self.radius - half - 18)
        self.band(surface, (255, 170, 60, 80), self.radius - half - 18, self.radius - half - 6)
        self.band(surface, (255, 200, 90, 120), self.radius - half - 6, self.radius + half + 6)
        self.band(surface, (255, 245, 205, 255), self.radius - half, self.radius + half)


bomb_disc = []


def get_bomb_disc() -> pygame.Surface:
    if bomb_disc:
        return bomb_disc[0]
    size = 512
    disc = pygame.Surface((size, size), pygame.SRCALPHA)
    middle = size // 2
    for radius in range(middle, 0, -1):
        t = radius / middle
        if t < 0.8:
            alpha = 150 + 85 * (t / 0.8)
            mix = t / 0.8
        else:
            alpha = 235 * (1 - (t - 0.8) / 0.2) ** 1.5
            mix = 1.0
        color = (int(120 + 105 * mix), int(225 + 30 * mix), int(95 + 120 * mix), int(alpha))
        pygame.draw.circle(disc, color, (middle, middle), radius)
    bomb_disc.append(disc)
    return disc


class StinkPulse:
    def __init__(self, player: Player, damage) -> None:
        self.player = player
        self.damage = damage
        self.time = 0.0
        self.duration = 1.0
        self.max_radius = 250
        self.alive = True
        self.hit_boss = False

    def radius(self) -> float:
        progress = self.time / self.duration
        return 30 + (self.max_radius - 30) * (1 - (1 - progress) ** 2)

    def update(self, dt: float) -> None:
        self.time += dt
        if self.time >= self.duration:
            self.alive = False

    def draw(self, surface: pygame.Surface) -> None:
        progress = self.time / self.duration
        fade = 1.0
        if progress > 0.55:
            fade = 1 - (progress - 0.55) / 0.45
        diameter = int(self.radius() * 2)
        disc = pygame.transform.smoothscale(get_bomb_disc(), (diameter, diameter))
        disc.set_alpha(int(255 * fade))
        surface.blit(disc, disc.get_rect(center=(self.player.x, self.player.y)))
