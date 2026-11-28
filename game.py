from __future__ import annotations

import math
import random

import pygame

import assets
import attacks
from hazards import FIELD_H, FIELD_W, Needle, StinkPulse
from story import CRUISER_FIGHT_SCRIPT, NAMES, fill_name, speaker_name
from vn import TextBox, get_sprite

FIELD_X = 48
FIELD_Y = 24
SIDEBAR_X = 680
MAX_BEANS = 2

ROAD_SPEED = 1000
MAX_CHARGE = 4.25
PLAYER_SIZE = 80

DIFFICULTIES = {
    "Easy": {"hearts": 3, "gas_kept_per_hit": 1},
    "Medium": {"hearts": 3, "gas_kept_per_hit": 0},
    "Hard": {"hearts": 2, "gas_kept_per_hit": 0},
}
options = {"show_hitbox": False, "difficulty": "Hard"}


def difficulty_settings() -> dict:
    return DIFFICULTIES[options["difficulty"]]


ACTION_TIMES = {"fall": 1.4, "girls_arrive": 1.6, "stand_up": 1.2, "merge": 2.4}

BOSS_IDLE_FILES = {
    "SB": ["sb_boss_idle1.png", "sb_boss_idle2.png"],
    "XJ": ["xj_boss_idle1.png", "xj_boss_idle2.png"],
    "CR": ["cr_boss_idle1.png", "cr_boss_idle2.png"],
}
BOSS_ATTACK_FILES = {
    "SB": ["sb_boss_attack.png"],
    "XJ": ["xj_boss_attack1.png", "xj_boss_attack2.png"],
    "CR": ["cr_boss_attack.png"],
}
BOSS_SPRITE_SCALE = 2
MOVING_BOSSES = {"XJ"}
MOVE_THRESHOLD = 15
MAX_LEAN = 8
IDLE_FRAME_MS = 450
ATTACK_FRAME_MS = {"SB": 450, "XJ": 260, "CR": 450}

FINALE_HP = 0.25

LEVELS = {
    1: {
        "boss": "SB",
        "regular_time": 38,
        "intensity": 1.0,
        "hp": 240,
        "music": "boss_subaru",
        "attacks": [
            (attacks.cone_rows, {"rows": 6, "gap": 3, "speed": 240}),
            (attacks.tire_ring, {"count": 8, "speed": 280}),
            (attacks.cone_rows, {"rows": 8, "gap": 3, "speed": 270}),
            (attacks.pleiades, {}),
            (attacks.tire_ring, {"count": 10, "speed": 300, "interval": 0.3}),
        ],
    },
    2: {
        "boss": "XJ",
        "regular_time": 42,
        "intensity": 1.45,
        "hp": 400,
        "music": "boss_xj",
        "attacks": [
            (attacks.cone_rows, {"rows": 6, "gap": 3, "speed": 300}),
            (attacks.beam_fan, {"volleys": 3}),
            (attacks.tire_spiral, {}),
            (attacks.stomp_quake, {}),
            (attacks.side_walls, {"walls": 4}),
            (attacks.headlights, {"volleys": 4, "sweep": 0.3}),
            (attacks.tire_ring, {"count": 12, "speed": 340, "interval": 0.27}),
            (attacks.cone_rows, {"rows": 8, "gap": 2, "speed": 320}),
            (attacks.beam_fan, {"volleys": 4}),
            (attacks.side_walls, {"walls": 5, "speed": 230}),
        ],
    },
    3: {
        "boss": "CR",
        "regular_time": 45,
        "intensity": 1.8,
        "hp": 560,
        "music": "boss_cruiser",
        "attacks": [
            (attacks.tire_ring, {"count": 8, "speed": 300}),
            (attacks.taser_fan, {"volleys": 2}),
            (attacks.cone_rows, {"rows": 5, "gap": 3, "speed": 290}),
            (attacks.big_swipe, {}),
        ],
        "attacks_after_aura": [
            (attacks.taser_grid, {"volleys": 5}),
            (attacks.roadblock, {"rows": 4}),
            (attacks.siren_flash, {}),
            (attacks.tire_spiral, {"shots": 40, "speed": 250}),
            (attacks.beam_fan, {"volleys": 4}),
            (attacks.needle_double, {}),
            (attacks.taser_fan, {"volleys": 3}),
            (attacks.cone_rows, {"rows": 8, "gap": 2, "speed": 320}),
            (attacks.side_walls, {"walls": 5, "speed": 240}),
            (attacks.siren_flash, {}),
            (attacks.needle_sweep, {}),
            (attacks.tire_ring, {"count": 12, "speed": 340, "interval": 0.25}),
        ],
    },
}


class Player:
    def __init__(self) -> None:
        self.x = FIELD_W / 2
        self.y = FIELD_H - 110
        self.speed = 330
        self.radius = 7
        self.hearts = difficulty_settings()["hearts"]
        self.canisters = 0
        self.beans = 0
        self.charge = 0.0
        self.charging = False
        self.lunge = None
        self.lunge_start_y = 0
        self.lunge_target_y = 0
        self.lunge_damage = 0
        self.lunge_hit = False
        self.lunge_cooldown = 0.0
        self.invincible = 0.0
        self.spin_time = 0.0
        self.spin_vx = 0
        self.spin_vy = 0
        self.angle = 0.0
        self.time = 0.0
        self.downed = False
        self.is_super = False
        self.shine = 0.0
        self.dead = False
        self.frames = [self.load_sprite("man_danmaku1.png"), self.load_sprite("man_danmaku2.png")]
        self.charge_frame = self.load_sprite("man_danmaku_charge.png")
        self.attack_frame = self.load_sprite("man_danmaku_attack.png")
        self.super_frames = [
            self.load_sprite("man_super_danmaku1.png"),
            self.load_sprite("man_super_danmaku2.png"),
        ]
        self.super_charge_frame = self.load_sprite("man_super_danmaku_charge.png")
        self.super_attack_frame = self.load_sprite("man_super_danmaku_attack.png")

    def load_sprite(self, name: str) -> pygame.Surface:
        return assets.scale_image(name, PLAYER_SIZE, PLAYER_SIZE)

    def damage_multiplier(self) -> float:
        return 1 + 0.25 * self.canisters

    def can_act(self) -> bool:
        return self.spin_time <= 0 and self.lunge is None and not self.downed and not self.dead

    def update(self, dt: float, keys) -> None:
        self.time += dt
        self.invincible = max(0, self.invincible - dt)
        self.lunge_cooldown = max(0, self.lunge_cooldown - dt)
        if self.downed or self.dead:
            return
        if self.spin_time > 0:
            self.update_spin(dt)
            return
        if self.lunge:
            self.update_lunge(dt)
            return

        holding = keys[pygame.K_z] or keys[pygame.K_j]
        if holding and self.lunge_cooldown <= 0:
            if not self.charging:
                assets.play_sound("charge_start")
            self.charging = True
            was_full = self.charge >= MAX_CHARGE
            self.charge = min(self.charge + dt, MAX_CHARGE)
            if self.charge >= MAX_CHARGE and not was_full:
                assets.play_sound("charge_full")
        elif self.charging:
            self.start_lunge()
            return

        move_x = 0
        move_y = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_y += 1

        speed = self.speed
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            speed *= 0.45
        if self.charging:
            speed *= 0.4
            move_y = 0
        if move_x != 0 and move_y != 0:
            speed *= 0.7071
        self.x += move_x * speed * dt
        self.y += move_y * speed * dt
        self.keep_inside()

    def keep_inside(self) -> None:
        self.x = max(30, min(FIELD_W - 30, self.x))
        self.y = max(40, min(FIELD_H - 40, self.y))

    def start_lunge(self) -> None:
        ratio = self.charge / MAX_CHARGE
        distance = 140 + 400 * ratio
        assets.play_sound("lunge")
        self.lunge = "out"
        self.lunge_start_y = self.y
        self.lunge_target_y = max(40, self.y - distance)
        self.lunge_damage = (2 + 38 * ratio**1.5) * self.damage_multiplier()
        self.lunge_hit = False
        self.charging = False
        self.charge = 0.0

    def update_lunge(self, dt: float) -> None:
        if self.lunge == "out":
            self.y -= 1500 * dt
            if self.y <= self.lunge_target_y:
                self.y = self.lunge_target_y
                self.lunge = "back"
        else:
            self.y += 1000 * dt
            if self.y >= self.lunge_start_y:
                self.y = self.lunge_start_y
                self.lunge = None
                self.lunge_cooldown = 0.25

    def update_spin(self, dt: float) -> None:
        self.spin_time -= dt
        self.angle += 900 * dt
        self.x += self.spin_vx * dt
        self.y += self.spin_vy * dt
        self.spin_vx *= 0.97
        self.spin_vy *= 0.97
        self.keep_inside()
        if self.spin_time <= 0:
            self.angle = 0

    def hit(self, spin: bool = False) -> bool:
        if self.invincible > 0 or self.dead:
            return False
        if self.hearts == 0:
            self.dead = True
            return True
        self.hearts -= 1
        if difficulty_settings()["gas_kept_per_hit"]:
            self.canisters = max(0, self.canisters - 1)
        else:
            self.canisters = 0
        self.invincible = 2.0
        self.charging = False
        self.charge = 0.0
        if spin and self.lunge is None:
            self.spin_time = 0.8
            direction = random.uniform(0, math.tau)
            self.spin_vx = math.cos(direction) * 320
            self.spin_vy = math.sin(direction) * 320
        return True

    def current_sprite(self) -> pygame.Surface:
        frames = self.frames
        charge_frame = self.charge_frame
        attack_frame = self.attack_frame
        if self.is_super:
            frames = self.super_frames
            charge_frame = self.super_charge_frame
            attack_frame = self.super_attack_frame
        if self.lunge:
            return attack_frame
        if self.charging:
            return charge_frame
        return frames[int(self.time * 4) % 2]

    def draw(self, surface: pygame.Surface) -> None:
        sprite = self.current_sprite()
        if self.invincible > 0 or self.downed:
            sprite = sprite.copy()
            pulse = int(70 + 60 * math.sin(self.time * 9))
            sprite.fill((pulse + 40, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        elif self.shine > 0:
            sprite = self.add_stink_shine(sprite)
        if self.angle != 0:
            sprite = pygame.transform.rotate(sprite, self.angle)
        surface.blit(sprite, sprite.get_rect(center=(self.x, self.y)))

        if options["show_hitbox"]:
            pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 5)
            pygame.draw.circle(surface, (220, 30, 30), (int(self.x), int(self.y)), 5, 2)

    def add_stink_shine(self, sprite: pygame.Surface) -> pygame.Surface:
        beat = 0.5 + 0.5 * math.sin(self.time * 5.5)
        amount = self.shine * (0.3 + 0.7 * beat)
        shined = sprite.copy()
        shined.fill(
            (int(255 - 125 * amount), 255, int(255 - 175 * amount)), special_flags=pygame.BLEND_RGB_MULT
        )
        shined.fill((int(10 * amount), int(55 * amount), 0), special_flags=pygame.BLEND_RGB_ADD)
        return shined


def load_boss_frames(names) -> list[pygame.Surface]:
    frames = []
    for name in names:
        image = assets.load_image(name)
        size = (image.get_width() * BOSS_SPRITE_SCALE, image.get_height() * BOSS_SPRITE_SCALE)
        frames.append(pygame.transform.scale(image, size))
    return frames


class Boss:
    def __init__(self, config, level: Level) -> None:
        self.level = level
        self.key = config["boss"]
        self.name = NAMES[self.key]
        self.max_hp = config["hp"]
        self.hp = self.max_hp
        self.hp_floor = 0
        self.x = FIELD_W / 2
        self.y = -90
        self.base_y = 150
        self.radius = 40
        self.time = 0.0
        self.hold = False
        self.flash = 0.0
        self.attack_list = config["attacks"]
        self.loop = True
        self.attack_index = 0
        self.pattern_count = 0
        self.generator = None
        self.wait = 1.0
        self.out_of_attacks = False
        self.frames = load_boss_frames(BOSS_IDLE_FILES[self.key])
        self.attack_frames = load_boss_frames(BOSS_ATTACK_FILES[self.key])
        self.attack_pose = 0.0
        self.velocity_x = 0.0
        self.facing = 1
        self.lean = 0.0

    def set_attacks(self, attack_list, loop: bool = True) -> None:
        self.attack_list = attack_list
        self.loop = loop
        self.attack_index = 0
        self.generator = None
        self.out_of_attacks = False
        self.wait = 1.5
        self.hold = False

    def take_damage(self, amount: float) -> None:
        self.hp = max(self.hp - amount, self.hp_floor)
        self.flash = 0.12

    def sway(self, dt: float) -> None:
        self.flash = max(0, self.flash - dt)
        if self.hold:
            self.velocity_x = 0.0
        else:
            self.time += dt
            self.attack_pose -= dt
            previous_x = self.x
            self.x = FIELD_W / 2 + math.sin(self.time * 0.7) * 150
            self.y = self.base_y + math.sin(self.time * 1.4) * 12
            self.velocity_x = (self.x - previous_x) / dt if dt > 0 else 0.0
        if abs(self.velocity_x) > MOVE_THRESHOLD:
            self.facing = 1 if self.velocity_x > 0 else -1
        target_lean = -max(-1.0, min(1.0, self.velocity_x / 105)) * MAX_LEAN
        self.lean += (target_lean - self.lean) * min(1.0, dt * 8)

    def is_moving(self) -> bool:
        return abs(self.velocity_x) > MOVE_THRESHOLD

    def update_attacks(self, dt: float) -> None:
        if self.out_of_attacks:
            return
        self.wait -= dt
        while self.wait <= 0:
            if self.generator is None:
                if self.attack_index >= len(self.attack_list) and not self.loop:
                    self.out_of_attacks = True
                    return
                function, options = self.attack_list[self.attack_index % len(self.attack_list)]
                self.generator = function(self.level, self, **options)
                self.level.show_banner(attacks.ATTACK_NAMES[function])
                self.attack_pose = 1.6
                self.attack_index += 1
            try:
                self.wait += next(self.generator)
            except StopIteration:
                self.generator = None
                self.pattern_count += 1
                self.wait += 0.8

    def draw(self, surface: pygame.Surface) -> None:
        ticks = pygame.time.get_ticks()
        if self.hold or self.attack_pose > 0:
            frames = self.attack_frames
            frame = frames[ticks // ATTACK_FRAME_MS[self.key] % len(frames)]
        elif self.key in MOVING_BOSSES and self.is_moving():
            frame = self.frames[1]
        else:
            frame = self.frames[ticks // IDLE_FRAME_MS % len(self.frames)]
        if self.key in MOVING_BOSSES:
            if self.facing == -1:
                frame = pygame.transform.flip(frame, True, False)
            if abs(self.lean) > 0.2:
                frame = pygame.transform.rotate(frame, self.lean)
        if self.flash > 0:
            frame = frame.copy()
            frame.fill((90, 90, 90), special_flags=pygame.BLEND_RGB_ADD)
        surface.blit(frame, frame.get_rect(center=(self.x, self.y)))


class Level:
    def __init__(self, number: int, after_aura: bool = False, start_at_boss: bool = False) -> None:
        self.number = number
        self.config = LEVELS[number]
        self.player = Player()
        self.boss = None
        self.bullets = []
        self.zones = []
        self.pulses = []
        self.pickups = []
        self.spawn_timers = {"cone": 1.0, "tire": 3.0, "gas": 4.0, "beans": 7.0}
        self.intensity = self.config["intensity"]
        self.finished = False
        self.game_over = False
        self.reached_aura = after_aura
        self.finale_started = False
        self.finale_done = False
        self.state = "regular"
        self.state_time = 0.0
        self.road_offset = 0.0
        self.road_factor = 1.0
        self.shown_hp = 0.0
        self.defeat_time = 0.0

        self.shake_time = 0.0
        self.shake_total = 1.0
        self.shake_power = 0
        self.freeze_time = 0.0
        self.floaters = []
        self.banner_text = None
        self.banner_time = 0.0

        self.script_index = 0
        self.action = None
        self.action_time = 0.0
        self.flash_alpha = 0
        self.girls_visible = False
        self.girl_positions = []
        self.girl_frames = {}
        if number == 3:
            self.girl_frames = self.make_girl_frames()
        self.speaker = None
        self.box = TextBox((SIDEBAR_X, 440, 560, 240), 26)

        self.field = pygame.Surface((FIELD_W, FIELD_H))
        self.overlay = pygame.Surface((FIELD_W, FIELD_H), pygame.SRCALPHA)
        self.road = assets.scale_image("bg_road_danmaku.png", FIELD_W, int(510 * FIELD_W / 392))
        self.backdrop = self.make_backdrop()
        self.heart = assets.scale_image("heart.png", 38, 38)
        self.heart_gray = assets.make_gray(self.heart)
        self.can = assets.scale_image("gas_canister.png", 40, 40)
        self.can_gray = assets.make_gray(self.can)
        self.bean_can = assets.scale_image("beans_can.png", 40, 40)
        self.bean_can_gray = assets.make_gray(self.bean_can)

        if after_aura:
            self.start_after_aura()
        else:
            assets.play_music("race")
            if start_at_boss:
                self.state_time = self.config["regular_time"]

    def make_girl_frames(self) -> dict[str, list[pygame.Surface]]:
        return {who: load_boss_frames(BOSS_IDLE_FILES[who]) for who in ("SB", "XJ")}

    def make_backdrop(self) -> pygame.Surface:
        backdrop = assets.load_background("bg_tokyo_vn.jpg").copy()
        shade = pygame.Surface(backdrop.get_size(), pygame.SRCALPHA)
        shade.fill((8, 8, 20, 205))
        backdrop.blit(shade, (0, 0))
        pygame.draw.rect(backdrop, (200, 200, 215), (FIELD_X - 4, FIELD_Y - 4, FIELD_W + 8, FIELD_H + 8), 4)
        return backdrop

    def start_after_aura(self) -> None:
        self.boss = Boss(self.config, self)
        self.boss.y = self.boss.base_y
        self.power_up()
        self.shown_hp = 1.0
        self.state = "boss"
        assets.play_music(self.config["music"])

    def power_up(self) -> None:
        self.player.hearts = difficulty_settings()["hearts"]
        self.player.canisters = 4
        self.player.beans = MAX_BEANS
        self.player.is_super = True
        self.player.shine = 1.0
        self.reached_aura = True
        self.boss.hp = self.boss.max_hp
        self.boss.hp_floor = 0
        self.boss.set_attacks(self.config["attacks_after_aura"])

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.state == "cutscene":
            advance_keys = (pygame.K_z, pygame.K_j, pygame.K_RETURN, pygame.K_SPACE)
            pressed = event.type == pygame.KEYDOWN and event.key in advance_keys
            clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
            if (pressed or clicked) and self.action is None:
                self.advance_dialogue()
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_x, pygame.K_k):
            self.use_stink_bomb()

    def use_stink_bomb(self) -> None:
        if not self.player.can_act() or self.player.beans < 1:
            return
        if self.state not in ("regular", "boss_entry", "boss"):
            return
        self.player.beans -= 1
        damage = 10 * self.player.damage_multiplier()
        self.pulses.append(StinkPulse(self.player, damage))
        assets.play_sound("stink_bomb")
        self.add_shake(4, 0.25)

    def add_shake(self, power, time) -> None:
        if self.shake_time <= 0 or power >= self.shake_power:
            self.shake_power = power
            self.shake_time = time
            self.shake_total = time

    def show_banner(self, text: str) -> None:
        self.banner_text = text
        self.banner_time = 0.0

    def damage_boss(self, amount: float, punch: bool) -> None:
        self.boss.take_damage(amount)
        assets.play_sound("boss_hit")
        color = (255, 255, 255)
        if amount >= 35:
            color = (255, 150, 40)
        elif amount >= 18:
            color = (255, 235, 90)
        size = int(26 + min(30, amount * 0.7))
        self.floaters.append(
            [self.boss.x + random.uniform(-20, 20), self.boss.y - 50, str(int(amount)), 0.9, color, size]
        )
        if punch:
            self.freeze_time = 0.07
            self.add_shake(6, 0.2)

    def update_effects(self, dt: float) -> None:
        self.shake_time = max(0, self.shake_time - dt)
        self.banner_time += dt
        for floater in self.floaters:
            floater[1] -= 60 * dt
            floater[3] -= dt
        self.floaters = [f for f in self.floaters if f[3] > 0]

    def update(self, dt: float) -> None:
        if self.freeze_time > 0:
            self.freeze_time -= dt
            return
        self.update_effects(dt)
        self.state_time += dt
        if self.state != "cutscene" and self.road_factor < 1.0:
            self.road_factor = min(1.0, self.road_factor + dt)
        if self.state == "regular":
            self.update_regular(dt)
        elif self.state == "boss_entry":
            self.update_boss_entry(dt)
        elif self.state == "boss":
            self.update_boss(dt)
        elif self.state == "cutscene":
            self.update_cutscene(dt)
        elif self.state == "defeated":
            self.update_defeated(dt)
        elif self.state == "dying":
            self.update_dying(dt)

    def change_state(self, name: str) -> None:
        self.state = name
        self.state_time = 0.0

    def update_regular(self, dt: float) -> None:
        attacks.regular_spawns(self, dt)
        self.update_play(dt)
        if self.state_time >= self.config["regular_time"]:
            self.boss = Boss(self.config, self)
            assets.play_music(self.config["music"])
            self.change_state("boss_entry")

    def update_boss_entry(self, dt: float) -> None:
        progress = min(1.0, self.state_time / 2.2)
        self.boss.y = -90 + (self.boss.base_y + 90) * (1 - (1 - progress) ** 2)
        self.shown_hp = min(1.0, self.state_time / 2.2)
        self.update_play(dt)
        if self.state_time >= 2.2:
            if self.number == 3:
                self.boss.hp_floor = self.boss.max_hp * 0.9
                self.boss.set_attacks(self.config["attacks"], loop=False)
            self.change_state("boss")

    def update_finale(self) -> None:
        boss = self.boss
        if not self.reached_aura or self.number != 3 or self.finale_done:
            return
        if not self.finale_started and boss.hp <= boss.max_hp * FINALE_HP:
            self.finale_started = True
            self.bullets.clear()
            self.zones.clear()
            boss.set_attacks([(attacks.full_pursuit, {})], loop=False)
            boss.wait = 0.5
        elif self.finale_started and boss.out_of_attacks:
            self.finale_done = True
            boss.set_attacks(self.config["attacks_after_aura"])

    def update_boss(self, dt: float) -> None:
        self.boss.sway(dt)
        self.boss.update_attacks(dt)
        self.update_finale()
        self.shown_hp = self.boss.hp / self.boss.max_hp
        self.update_play(dt)
        if self.boss.hp <= 0 and self.state == "boss":
            self.bullets.clear()
            self.zones.clear()
            self.banner_text = None
            assets.play_sound("boss_defeat")
            self.add_shake(12, 0.8)
            self.change_state("defeated")

    def update_defeated(self, dt: float) -> None:
        self.shown_hp = 0
        self.update_play(dt, harmful=False)
        if self.state_time > 2.2:
            self.finished = True

    def update_dying(self, dt: float) -> None:
        self.update_play(dt, harmful=False)
        if self.state_time > 1.6:
            self.game_over = True

    def update_play(self, dt: float, harmful: bool = True) -> None:
        keys = pygame.key.get_pressed()
        player = self.player
        player.update(dt, keys)
        if self.state != "dying" and self.state != "defeated":
            self.road_offset += ROAD_SPEED * dt * self.road_factor

        for group in (self.bullets, self.zones, self.pulses, self.pickups):
            for thing in group:
                thing.update(dt)

        self.check_lunge()
        self.check_pulses()
        if harmful:
            self.check_player_hits()
        self.check_pickups()

        self.bullets = [b for b in self.bullets if b.alive]
        self.zones = [z for z in self.zones if z.alive]
        self.pulses = [p for p in self.pulses if p.alive]
        self.pickups = [p for p in self.pickups if p.alive]

    def boss_can_be_hit(self) -> bool:
        return self.boss is not None and self.state == "boss"

    def check_lunge(self) -> None:
        player = self.player
        if player.lunge != "out" or player.lunge_hit or not self.boss_can_be_hit():
            return
        distance = math.hypot(player.x - self.boss.x, player.y - self.boss.y)
        if distance < self.boss.radius + 36:
            self.damage_boss(player.lunge_damage, True)
            player.lunge_hit = True
            player.lunge = "back"

    def check_pulses(self) -> None:
        for pulse in self.pulses:
            radius = pulse.radius()
            for bullet in self.bullets:
                if math.hypot(bullet.x - self.player.x, bullet.y - self.player.y) < radius + bullet.radius:
                    bullet.alive = False
            if pulse.hit_boss or not self.boss_can_be_hit():
                continue
            if (
                math.hypot(self.boss.x - self.player.x, self.boss.y - self.player.y)
                < radius + self.boss.radius
            ):
                self.damage_boss(pulse.damage, False)
                pulse.hit_boss = True

    def check_player_hits(self) -> None:
        player = self.player
        for zone in self.zones:
            if isinstance(zone, Needle) and zone.deadly and zone.hits(player.x, player.y, player.radius):
                self.start_cutscene()
                return

        if player.invincible > 0:
            return
        for bullet in self.bullets:
            if bullet.touches(player.x, player.y, player.radius):
                bullet.alive = False
                self.register_hit(spin=(bullet.kind == "cone"))
                return
        for zone in self.zones:
            if zone.hits(player.x, player.y, player.radius):
                self.register_hit()
                return

    def register_hit(self, spin: bool = False) -> None:
        if not self.player.hit(spin):
            return
        assets.play_sound("hurt")
        self.add_shake(9, 0.35)
        if self.player.dead:
            self.bullets.clear()
            self.zones.clear()
            assets.stop_music()
            self.change_state("dying")

    def check_pickups(self) -> None:
        for pickup in self.pickups:
            if pickup.touches(self.player.x, self.player.y, self.player.radius + 20):
                pickup.alive = False
                if pickup.kind == "beans":
                    self.player.beans = min(MAX_BEANS, self.player.beans + 1)
                else:
                    self.player.canisters = min(4, self.player.canisters + 1)
                assets.play_sound("pickup")

    def start_cutscene(self) -> None:
        self.bullets.clear()
        self.zones.clear()
        self.pulses.clear()
        self.pickups.clear()
        self.banner_text = None
        self.player.charging = False
        self.player.charge = 0
        self.player.lunge = None
        self.player.spin_time = 0
        self.player.angle = 0
        self.boss.hold = True
        self.script_index = 0
        self.action = None
        self.change_state("cutscene")
        self.advance_script()

    def advance_dialogue(self) -> None:
        if not self.box.finished():
            self.box.finish()
        else:
            self.advance_script()

    def advance_script(self) -> None:
        if self.script_index >= len(CRUISER_FIGHT_SCRIPT):
            self.end_cutscene()
            return
        step = CRUISER_FIGHT_SCRIPT[self.script_index]
        self.script_index += 1
        if step[0] == "say":
            self.speaker = step[1]
            name = speaker_name(step[1]) if step[1] else None
            self.box.set_line(name, fill_name(step[2]))
        else:
            self.action = step[1]
            self.action_time = 0.0
            if self.action == "fall":
                assets.play_sound("hurt")
                self.add_shake(10, 0.4)

    def end_cutscene(self) -> None:
        self.girls_visible = False
        self.boss.hold = False
        self.reached_aura = True
        self.change_state("boss")

    def update_cutscene(self, dt: float) -> None:
        self.box.update(dt)
        self.player.time += dt
        self.road_factor = max(0.0, self.road_factor - dt * 1.5)
        self.boss.sway(dt)
        if self.action is None:
            return
        self.action_time += dt
        progress = min(1.0, self.action_time / ACTION_TIMES[self.action])
        if self.action == "fall":
            self.player.downed = True
            self.player.x += (FIELD_W / 2 - self.player.x) * min(1, dt * 4)
            self.player.y += (FIELD_H - 150 - self.player.y) * min(1, dt * 4)
        elif self.action == "girls_arrive":
            self.girls_visible = True
            self.move_girls_in(progress)
        elif self.action == "stand_up":
            self.player.downed = False
            self.player.shine = 0.4 * progress
        elif self.action == "merge":
            self.update_merge(progress)
        if progress >= 1.0:
            self.finish_action()

    def move_girls_in(self, progress: float) -> None:
        eased = 1 - (1 - progress) ** 2
        start_left = -60
        start_right = FIELD_W + 60
        target_left = self.player.x - 120
        target_right = self.player.x + 120
        left = start_left + (target_left - start_left) * eased
        right = start_right + (target_right - start_right) * eased
        self.girl_positions = [("SB", left, self.player.y - 10), ("XJ", right, self.player.y - 10)]

    def update_merge(self, progress: float) -> None:
        if progress >= 0.55 and not self.player.is_super:
            self.player.is_super = True
            self.player.shine = 1.0
            assets.play_sound("power_up")
        if progress < 0.45:
            pull = (progress / 0.45) ** 2
            gap = 120 * (1 - pull)
            y = self.player.y - 10
            self.girl_positions = [("SB", self.player.x - gap, y), ("XJ", self.player.x + gap, y)]
        else:
            self.girls_visible = False
        if progress < 0.45:
            self.flash_alpha = 0
        elif progress < 0.6:
            self.flash_alpha = int(255 * (progress - 0.45) / 0.15)
        else:
            self.flash_alpha = int(255 * max(0, 1 - (progress - 0.6) / 0.4))

    def finish_action(self) -> None:
        if self.action == "fall":
            self.player.downed = True
        if self.action == "merge":
            self.flash_alpha = 0
            self.power_up()
            self.road_factor = 0.0
        self.action = None
        self.advance_script()

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(self.backdrop, (0, 0))
        self.draw_field()
        shake_x = 0
        shake_y = 0
        if self.shake_time > 0:
            amount = self.shake_power * self.shake_time / self.shake_total
            shake_x = int(random.uniform(-amount, amount))
            shake_y = int(random.uniform(-amount, amount))
        screen.blit(self.field, (FIELD_X + shake_x, FIELD_Y + shake_y))
        self.draw_sidebar(screen)
        if self.flash_alpha > 0:
            flash = pygame.Surface(screen.get_size())
            flash.fill((255, 255, 255))
            flash.set_alpha(self.flash_alpha)
            screen.blit(flash, (0, 0))
        if self.state == "dying":
            self.draw_death_fade(screen)

    def draw_field(self) -> None:
        field = self.field
        height = self.road.get_height()
        offset = self.road_offset % height
        y = offset - height
        while y < FIELD_H:
            field.blit(self.road, (0, y))
            y += height

        self.overlay.fill((0, 0, 0, 0))
        for zone in self.zones:
            zone.draw(self.overlay)
        for pulse in self.pulses:
            pulse.draw(self.overlay)
        field.blit(self.overlay, (0, 0))

        for pickup in self.pickups:
            pickup.draw(field)
        if self.boss:
            self.draw_boss(field)
        if self.girls_visible:
            self.draw_girls(field)
        if not self.player.dead:
            self.player.draw(field)
        for bullet in self.bullets:
            bullet.draw(field)
        self.draw_floaters(field)
        if self.boss and self.state in ("boss_entry", "boss", "defeated"):
            self.draw_boss_bar(field)
        if self.banner_text and self.state == "boss":
            self.draw_banner(field)

    def draw_floaters(self, field: pygame.Surface) -> None:
        for x, y, text, life, color, size in self.floaters:
            font = assets.get_font(size)
            label = font.render(text, True, color)
            label.set_alpha(int(255 * min(1.0, life / 0.3)))
            field.blit(label, label.get_rect(center=(x, y)))

    def draw_banner(self, field: pygame.Surface) -> None:
        if self.banner_time > 2.6:
            return
        text = assets.get_font(28).render(self.banner_text, True, (255, 255, 255))
        width = text.get_width() + 50
        slide = min(1.0, self.banner_time / 0.25)
        fade = min(1.0, (2.6 - self.banner_time) / 0.3)
        strip = pygame.Surface((width, 42), pygame.SRCALPHA)
        strip.fill((15, 15, 25, int(190 * fade)))
        text.set_alpha(int(255 * fade))
        strip.blit(text, (25, 5))
        field.blit(strip, (FIELD_W - width * slide, 38))

    def draw_boss(self, field: pygame.Surface) -> None:
        if self.state == "defeated":
            if int(self.state_time * 20) % 2 == 0:
                self.boss.draw(field)
            for ring in range(3):
                radius = int((self.state_time * 300 + ring * 60) % 260)
                pygame.draw.circle(field, (255, 255, 255), (int(self.boss.x), int(self.boss.y)), radius, 3)
            if self.state_time > 1.6:
                return
        else:
            self.boss.draw(field)

    def draw_boss_bar(self, field: pygame.Surface) -> None:
        font = assets.get_font(26)
        name = font.render(self.boss.name, True, (255, 255, 255))
        field.blit(name, (10, 6))
        left = name.get_width() + 22
        width = FIELD_W - left - 12
        pygame.draw.rect(field, (20, 20, 25), (left - 2, 12, width + 4, 14))
        pygame.draw.rect(field, (230, 90, 100), (left, 14, width * self.shown_hp, 10))

        if self.state == "boss_entry" and self.state_time < 2.8:
            fade = min(1.0, self.state_time / 0.4) * min(1.0, (2.8 - self.state_time) / 0.4)
            big = assets.get_font(80).render(self.boss.name, True, (255, 255, 255))
            big.set_alpha(int(255 * fade))
            field.blit(big, big.get_rect(center=(FIELD_W / 2, 300)))

    def add_gleam(self, sprite: pygame.Surface) -> pygame.Surface:
        width, height = sprite.get_size()
        shine = pygame.Surface((width, height))
        time = self.player.time
        start = ((time * 1.3) % 1.4 - 0.2) * (width + height)
        for offset in range(-12, 13):
            strength = int(255 * (1 - abs(offset) / 13))
            top = start + offset
            pygame.draw.line(shine, (strength, strength, strength), (top, 0), (top - height * 0.6, height), 2)
        glow = int(30 + 25 * math.sin(time * 6))
        shine.fill((glow, glow, glow), special_flags=pygame.BLEND_RGB_ADD)
        result = sprite.copy()
        result.blit(shine, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        return result

    def draw_girls(self, field: pygame.Surface) -> None:
        for who, x, y in self.girl_positions:
            frames = self.girl_frames[who]
            sprite = self.add_gleam(frames[int(self.player.time * 6) % len(frames)])
            field.blit(sprite, sprite.get_rect(center=(x, y)))

    def draw_death_fade(self, screen: pygame.Surface) -> None:
        amount = min(1.0, self.state_time / 1.4)
        fade = pygame.Surface(screen.get_size())
        fade.set_alpha(int(200 * amount))
        screen.blit(fade, (0, 0))

    def draw_sidebar(self, screen: pygame.Surface) -> None:
        card = pygame.Rect(SIDEBAR_X, 24, 560, 122)
        pygame.draw.rect(screen, (250, 250, 252), card, border_radius=14)
        pygame.draw.rect(screen, (30, 30, 40), card, 3, border_radius=14)
        title = assets.get_font(58).render("Driving Game", True, (0, 0, 0))
        screen.blit(title, title.get_rect(center=(card.centerx, card.y + 46)))
        subtitle = assets.get_font(30).render("Winner's Claim", True, (0, 0, 0))
        screen.blit(subtitle, subtitle.get_rect(center=(card.centerx, card.y + 94)))

        if self.state == "cutscene" and self.speaker:
            sprite = get_sprite(self.speaker, 330)
            screen.blit(sprite, (1255 - 330, 440 - 330 + 20))

        label_font = assets.get_font(34)
        screen.blit(label_font.render("Player", True, (255, 150, 160)), (SIDEBAR_X, 160))
        for i in range(difficulty_settings()["hearts"]):
            image = self.heart
            if i >= self.player.hearts:
                image = self.heart_gray
            screen.blit(image, (SIDEBAR_X + 130 + i * 44, 158))

        if self.state == "cutscene":
            self.box.draw(screen)
            return

        screen.blit(label_font.render("Gas", True, (150, 220, 255)), (SIDEBAR_X, 214))
        for i in range(4):
            image = self.can
            if i >= self.player.canisters:
                image = self.can_gray
            screen.blit(image, (SIDEBAR_X + 130 + i * 44, 212))
        multiplier = f"x{self.player.damage_multiplier():.1f}"
        screen.blit(assets.get_font(28).render(multiplier, True, (230, 230, 230)), (SIDEBAR_X + 316, 218))

        screen.blit(label_font.render("Beans", True, (255, 200, 120)), (SIDEBAR_X, 268))
        for i in range(MAX_BEANS):
            image = self.bean_can if i < self.player.beans else self.bean_can_gray
            screen.blit(image, (SIDEBAR_X + 130 + i * 44, 266))

        screen.blit(label_font.render("Charge", True, (170, 235, 120)), (SIDEBAR_X, 326))
        ratio = self.player.charge / MAX_CHARGE
        pygame.draw.rect(screen, (30, 30, 35), (SIDEBAR_X + 130, 334, 260, 20))
        bar_color = (120, 220, 70)
        if ratio >= 1 and int(self.player.time * 10) % 2 == 0:
            bar_color = (255, 240, 120)
        pygame.draw.rect(screen, bar_color, (SIDEBAR_X + 132, 336, 256 * ratio, 16))

        screen.blit(label_font.render(f"Stage {self.number}", True, (230, 230, 240)), (SIDEBAR_X, 384))

        self.draw_controls(screen)

    def draw_controls(self, screen: pygame.Surface) -> None:
        font = assets.get_font(24)
        lines = [
            "Move: WASD or arrow keys",
            "Slow move: hold Shift",
            "Stink punch: hold J or Z, let go to launch",
            "Stink bomb: K or X (uses 1 can of beans)",
            "Pause: Esc",
        ]
        y = 490
        for line in lines:
            screen.blit(font.render(line, True, (190, 190, 205)), (SIDEBAR_X, y))
            y += 32
