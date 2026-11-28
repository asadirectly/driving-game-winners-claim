from __future__ import annotations

import math
import random
from collections.abc import Iterator
from typing import TYPE_CHECKING

import pygame

import assets
from hazards import FIELD_H, FIELD_W, Beam, Bullet, Flash, Needle, Pickup, Shockwave, Zap

if TYPE_CHECKING:
    from game import Boss, Level


CONE_SIZE = 44
CONE_COLUMNS = FIELD_W // CONE_SIZE
GAP_PATTERN = [5, 7, 4, 6, 3, 8, 5, 2, 9, 6, 3, 7]

image_cache = {}


def cone_image():
    if "cone" not in image_cache:
        image_cache["cone"] = assets.scale_image("traffic_cone.png", CONE_SIZE, CONE_SIZE)
    return image_cache["cone"]


def tire_image():
    if "tire" not in image_cache:
        image_cache["tire"] = assets.scale_image("tire.png", 54, 54)
    return image_cache["tire"]


def new_cone(x: float, y: float, speed: float) -> Bullet:
    return Bullet("cone", x, y, 0, speed, cone_image(), 15)


def star_image() -> pygame.Surface:
    if "star" not in image_cache:
        size = 40
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size / 2
        points = []
        for i in range(10):
            radius = 18 if i % 2 == 0 else 8
            angle = math.radians(i * 36 - 90)
            points.append((center + math.cos(angle) * radius, center + math.sin(angle) * radius))
        pygame.draw.polygon(surface, (90, 150, 255), points)
        pygame.draw.polygon(surface, (235, 245, 255), points, 3)
        pygame.draw.circle(surface, (255, 255, 255), (center, center), 4)
        image_cache["star"] = surface
    return image_cache["star"]


def new_tire(x: float, y: float, vx: float, vy: float) -> Bullet:
    tire = Bullet("tire", x, y, vx, vy, tire_image(), 20)
    tire.turn_speed = (abs(vx) + abs(vy)) * 2.5
    return tire


def cone_rows(
    level: Level, boss: Boss, rows: int = 6, gap: int = 3, speed: float = 250, spacing: float = 1.1
) -> Iterator[float]:
    margin = (FIELD_W - CONE_COLUMNS * CONE_SIZE) / 2
    for row in range(rows):
        gap_start = GAP_PATTERN[(row + boss.pattern_count) % len(GAP_PATTERN)]
        for column in range(CONE_COLUMNS):
            if gap_start <= column < gap_start + gap:
                continue
            x = margin + column * CONE_SIZE + CONE_SIZE / 2
            level.bullets.append(new_cone(x, -30, speed))
        yield spacing
    yield 1.0


def tire_ring(
    level: Level, boss: Boss, count: int = 8, speed: float = 300, interval: float = 0.35
) -> Iterator[float]:
    ring = []
    for i in range(count):
        angle = math.radians(360 / count * i - 90)
        x = boss.x + math.cos(angle) * 110
        y = boss.y + math.sin(angle) * 90
        x = max(30, min(FIELD_W - 30, x))
        tire = new_tire(x, y, 0, 0)
        tire.turn_speed = 0
        level.bullets.append(tire)
        ring.append(tire)
        yield 0.08
    yield 0.6
    for tire in ring:
        tire.launch(level.player.x, level.player.y, speed)
        yield interval
    yield 1.2


def headlights(level: Level, boss: Boss, volleys: int = 3, sweep: float = 0.2) -> Iterator[float]:
    boss.hold = True
    for volley in range(volleys):
        direction = 1
        if volley % 2 == 1:
            direction = -1
        for side in (-1, 1):
            lamp_x = boss.x + side * 26
            lamp_y = boss.y + 36
            angle = math.atan2(level.player.y - lamp_y, level.player.x - lamp_x)
            level.zones.append(Beam(lamp_x, lamp_y, angle, 0.9, 1.3, sweep * direction))
        yield 2.7
    boss.hold = False
    yield 0.5


def taser_fan(level: Level, boss: Boss, volleys: int = 3) -> Iterator[float]:
    boss.hold = True
    for volley in range(volleys):
        start_x = boss.x
        start_y = boss.y + 30
        aim = math.atan2(level.player.y - start_y, level.player.x - start_x)
        for offset in (-0.4, 0, 0.4):
            angle = aim + offset
            end_x = start_x + math.cos(angle) * 1300
            end_y = start_y + math.sin(angle) * 1300
            level.zones.append(Zap(start_x, start_y, end_x, end_y))
        yield 1.7
    boss.hold = False
    yield 0.5


def needle_sweep(level: Level, boss: Boss) -> Iterator[float]:
    boss.hold = True
    level.zones.append(Needle(boss.x, boss.y, 420, 180, -90, 1.4, 2.4))
    yield 4.5
    boss.hold = False


def big_swipe(level: Level, boss: Boss) -> Iterator[float]:
    boss.hold = True
    level.zones.append(Needle(boss.x, boss.y, 1300, 0, 360, 1.6, 0.75, deadly=True))
    while True:
        yield 1.0


WALL_GAPS = [10, 3, 7, 1, 11, 5]


def side_walls(
    level: Level, boss: Boss, walls: int = 4, speed: float = 210, gap_rows: int = 4
) -> Iterator[float]:
    rows = FIELD_H // CONE_SIZE
    top = (FIELD_H - rows * CONE_SIZE) / 2
    for wall in range(walls):
        side = 1
        if wall % 2 == 1:
            side = -1
        gap_start = WALL_GAPS[(wall + boss.pattern_count) % len(WALL_GAPS)]
        x = -30
        if side == -1:
            x = FIELD_W + 30
        for row in range(rows):
            if gap_start <= row < gap_start + gap_rows:
                continue
            cone = new_cone(x, top + row * CONE_SIZE + CONE_SIZE / 2, 0)
            cone.vx = side * speed
            level.bullets.append(cone)
        yield 2.0
    yield 1.5


def tire_spiral(
    level: Level, boss: Boss, shots: int = 34, speed: float = 230, step=21, delay: float = 0.13
) -> Iterator[float]:
    boss.hold = True
    for i in range(shots):
        direction = math.radians(i * step)
        tire = new_tire(boss.x, boss.y + 20, math.cos(direction) * speed, math.sin(direction) * speed)
        level.bullets.append(tire)
        yield delay
    boss.hold = False
    yield 1.5


def beam_fan(level: Level, boss: Boss, volleys: int = 3) -> Iterator[float]:
    boss.hold = True
    for volley in range(volleys):
        shift = 0
        if volley % 2 == 1:
            shift = 20
        if volley % 4 == 2:
            shift = -20
        for base in (50, 90, 130):
            level.zones.append(Beam(boss.x, boss.y + 36, math.radians(base + shift), 1.0, 1.1))
        yield 2.6
    boss.hold = False
    yield 0.5


def taser_grid(level: Level, boss: Boss, volleys: int = 5) -> Iterator[float]:
    boss.hold = True
    first_columns = [48 + 96 * i for i in range(6)]
    second_columns = [96 + 96 * i for i in range(5)]
    for volley in range(volleys):
        columns = first_columns
        if volley % 2 == 1:
            columns = second_columns
        for x in columns:
            level.zones.append(Zap(x, 0, x, FIELD_H, 1.0, 0.35))
        if volley == volleys - 1:
            for y in (250, 350, 450, 550):
                level.zones.append(Zap(0, y, FIELD_W, y, 1.0, 0.35))
        yield 1.9
    boss.hold = False
    yield 0.5


def siren_flash(level: Level, boss: Boss) -> Iterator[float]:
    red = (255, 50, 60)
    blue = (60, 110, 255)
    purple = (190, 70, 220)
    left = [(0, 0, FIELD_W * 0.42, FIELD_H)]
    right = [(FIELD_W * 0.58, 0, FIELD_W * 0.42, FIELD_H)]
    outer = [(0, 0, FIELD_W * 0.28, FIELD_H), (FIELD_W * 0.72, 0, FIELD_W * 0.28, FIELD_H)]
    for rects, color in ((left, red), (right, blue), (outer, purple), (right, blue)):
        level.zones.append(Flash(rects, color, warn_time=1.3, flash_time=0.3))
        yield 1.9
    yield 0.5


def run_together(*generators: Iterator[float]) -> Iterator[float]:
    step = 0.05
    waits = [0.0] * len(generators)
    running = list(range(len(generators)))
    while running:
        for index in running[:]:
            waits[index] -= step
            if waits[index] <= 0:
                try:
                    waits[index] += next(generators[index])
                except StopIteration:
                    running.remove(index)
        yield step


def full_pursuit(level: Level, boss: Boss) -> Iterator[float]:
    boss.hold = True
    level.add_shake(10, 1.2)
    yield 1.5
    stages = (
        lambda: (
            tire_spiral(level, boss, shots=30, speed=210, step=23, delay=0.15),
            taser_grid(level, boss, 3),
        ),
        lambda: (beam_fan(level, boss, 3), cone_rows(level, boss, rows=5, gap=4, speed=240)),
        lambda: (siren_flash(level, boss), roadblock(level, boss, rows=2)),
        lambda: (needle_double(level, boss), tire_ring(level, boss, count=12, speed=300, interval=0.3)),
    )
    for stage in stages:
        yield from run_together(*stage())
        boss.hold = True
        level.add_shake(6, 0.5)
        yield 1.2
    boss.hold = False
    yield 1.0


def pleiades(level: Level, boss: Boss, rounds: int = 3, speed: float = 255) -> Iterator[float]:
    boss.hold = True
    for round_index in range(rounds):
        count = 8 + round_index * 2
        spin = 1.6 if round_index % 2 == 0 else -1.6
        offset = round_index * 0.5
        stars = []
        for i in range(count):
            star = Bullet("star", boss.x, boss.y, 0, 0, star_image(), 12)
            level.bullets.append(star)
            stars.append(star)
        elapsed = 0.0
        while elapsed < 1.1:
            elapsed += 0.03
            orbit = min(1.0, elapsed / 0.5) * 95
            for i, star in enumerate(stars):
                angle = offset + spin * elapsed + math.tau * i / count
                star.x = boss.x + math.cos(angle) * orbit
                star.y = boss.y + math.sin(angle) * orbit
                star.angle = elapsed * 120
            yield 0.03
        for i, star in enumerate(stars):
            angle = offset + spin * elapsed + math.tau * i / count
            star.vx = math.cos(angle) * speed
            star.vy = math.sin(angle) * speed
            star.turn_speed = 120
            yield 0.09
        yield 0.8
    boss.hold = False
    yield 0.8


def stomp_quake(level: Level, boss: Boss, waves: int = 5, speed: float = 270) -> Iterator[float]:
    boss.hold = True
    for wave in range(waves):
        yield 0.5
        level.add_shake(7, 0.4)
        side = random.choice((-1, 1))
        target_x = level.player.x + side * random.uniform(120, 230)
        if not 70 < target_x < FIELD_W - 70:
            target_x = level.player.x - side * random.uniform(120, 230)
        target_x = max(70, min(FIELD_W - 70, target_x))
        gap_angle = math.atan2(level.player.y - boss.y, target_x - boss.x)
        level.zones.append(Shockwave(boss.x, boss.y + 30, gap_angle, 0.62, speed))
        if wave >= 1:
            yield 0.5
            level.add_shake(5, 0.3)
            second_x = FIELD_W - target_x
            second_angle = math.atan2(level.player.y - boss.y, second_x - boss.x)
            level.zones.append(Shockwave(boss.x, boss.y + 30, second_angle, 0.62, speed))
        yield 1.3
    boss.hold = False
    yield 0.8


def roadblock(level: Level, boss: Boss, rows: int = 4) -> Iterator[float]:
    for row in range(rows):
        gap_start = GAP_PATTERN[(row + boss.pattern_count) % len(GAP_PATTERN)]
        margin = (FIELD_W - CONE_COLUMNS * CONE_SIZE) / 2
        for column in range(CONE_COLUMNS):
            if gap_start <= column < gap_start + 2:
                continue
            level.bullets.append(new_cone(margin + column * CONE_SIZE + CONE_SIZE / 2, -30, 330))
        yield 0.45
        tire = new_tire(boss.x, boss.y + 30, 0, 0)
        tire.launch(level.player.x, level.player.y, 380)
        level.bullets.append(tire)
        yield 0.85
    yield 1.0


def needle_double(level: Level, boss: Boss) -> Iterator[float]:
    boss.hold = True
    level.zones.append(Needle(boss.x, boss.y, 430, 180, -180, 1.5, 3.4))
    level.zones.append(Needle(boss.x, boss.y, 430, 0, -360, 1.5, 3.4))
    yield 5.5
    boss.hold = False


ATTACK_NAMES = {
    cone_rows: "Cone Zone",
    tire_ring: "Spare Tires",
    headlights: "High Beams",
    taser_fan: "Taser Takedown",
    needle_sweep: "Redline",
    big_swipe: "Speed Trap",
    side_walls: "Squeeze Play",
    tire_spiral: "Burnout",
    beam_fan: "Brights On",
    taser_grid: "Shock Lanes",
    siren_flash: "Sirens",
    roadblock: "Roadblock",
    needle_double: "Double Redline",
    full_pursuit: "FULL PURSUIT",
    pleiades: "Pleiades",
    stomp_quake: "Stomp Quake",
}


def regular_spawns(level: Level, dt: float) -> None:
    timers = level.spawn_timers
    for name in timers:
        timers[name] -= dt
    busy = level.intensity

    if timers["cone"] <= 0:
        timers["cone"] = random.uniform(0.35, 0.7) / busy
        level.bullets.append(new_cone(random.uniform(30, FIELD_W - 30), -30, random.uniform(260, 380)))

    if timers["tire"] <= 0:
        timers["tire"] = random.uniform(1.2, 2.2) / busy
        side = random.choice([-1, 1])
        x = -30 if side == 1 else FIELD_W + 30
        y = random.uniform(40, FIELD_H * 0.6)
        level.bullets.append(new_tire(x, y, side * random.uniform(200, 320), random.uniform(40, 220)))

    if timers["gas"] <= 0:
        timers["gas"] = random.uniform(6, 9)
        level.pickups.append(Pickup(random.uniform(40, FIELD_W - 40), -30))

    if timers["beans"] <= 0:
        timers["beans"] = random.uniform(8, 12)
        level.pickups.append(Pickup(random.uniform(40, FIELD_W - 40), -30, "beans"))
