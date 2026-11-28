from __future__ import annotations

import math
import random
from collections.abc import Iterator
from typing import TYPE_CHECKING

import assets
from hazards import FIELD_H, FIELD_W, Beam, Bullet, Flash, Needle, Pickup, Zap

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
    half = FIELD_W * 0.55
    left = [(0, 0, half, FIELD_H)]
    right = [(FIELD_W - half, 0, half, FIELD_H)]
    center = [(FIELD_W * 0.3, 0, FIELD_W * 0.4, FIELD_H)]
    outer = [(0, 0, FIELD_W * 0.3, FIELD_H), (FIELD_W * 0.7, 0, FIELD_W * 0.3, FIELD_H)]
    for rects, color in (
        (left, red),
        (right, blue),
        (center, purple),
        (outer, purple),
        (left, red),
        (right, blue),
    ):
        level.zones.append(Flash(rects, color))
        yield 1.5
    yield 0.5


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
