from __future__ import annotations

import pygame

import assets
from story import SCENES, SPRITES, fill_name, speaker_name
from tykes import TykeCrowd

CHARS_PER_SECOND = 55

sprite_cache = {}


def make_box_background(size) -> pygame.Surface:
    box = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(size[1]):
        amount = y / size[1]
        shade = int(105 - 60 * amount)
        pygame.draw.line(box, (shade, shade, shade + 5, 225), (0, y), (size[0], y))
    mask = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=14)
    box.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.rect(box, (200, 200, 205, 255), box.get_rect(), width=2, border_radius=14)
    return box


def wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
    lines = []
    line = ""
    for word in text.split(" "):
        if line == "":
            test = word
        else:
            test = line + " " + word
        if font.size(test)[0] <= max_width:
            line = test
            continue
        if line != "":
            lines.append(line)
        line = word
        while font.size(line)[0] > max_width:
            cut = len(line)
            while font.size(line[:cut])[0] > max_width:
                cut -= 1
            lines.append(line[:cut])
            line = line[cut:]
    lines.append(line)
    return lines


def draw_shadowed_text(
    surface: pygame.Surface, font: pygame.font.Font, text: str, color: tuple[int, ...], x: float, y: float
) -> None:
    shadow = font.render(text, True, (0, 0, 0))
    surface.blit(shadow, (x + 2, y + 2))
    surface.blit(font.render(text, True, color), (x, y))


class TextBox:
    def __init__(self, rect, text_size: int) -> None:
        self.rect = pygame.Rect(rect)
        self.text_size = text_size
        self.background = make_box_background(self.rect.size)
        self.name = None
        self.lines = []
        self.font = assets.get_font(text_size)
        self.total = 0
        self.shown = 0.0
        self.blink = 0.0

    def set_line(self, name: str, text: str) -> None:
        self.name = name
        self.font = assets.get_font(self.text_size, italic=(name is None))
        self.lines = wrap_text(text, self.font, self.rect.width - 60)
        self.total = 0
        for line in self.lines:
            self.total += len(line)
        self.shown = 0.0

    def finished(self) -> bool:
        return self.shown >= self.total

    def finish(self) -> None:
        self.shown = self.total

    def update(self, dt: float, fast=False) -> None:
        speed = CHARS_PER_SECOND
        if fast:
            speed *= 8
        self.shown += speed * dt
        self.blink += dt

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.background, self.rect)
        if self.name:
            name_font = assets.get_font(self.text_size + 2)
            tag = pygame.Rect(self.rect.x + 24, self.rect.y - 40, name_font.size(self.name)[0] + 44, 44)
            surface.blit(make_box_background(tag.size), tag)
            draw_shadowed_text(surface, name_font, self.name, (255, 255, 255), tag.x + 22, tag.y + 8)

        color = (255, 255, 255)
        if self.name is None:
            color = (225, 225, 235)
        letters_left = int(self.shown)
        y = self.rect.y + 24
        line_height = self.font.get_linesize() + 4
        for line in self.lines:
            if letters_left <= 0:
                break
            draw_shadowed_text(surface, self.font, line[:letters_left], color, self.rect.x + 30, y)
            letters_left -= len(line)
            y += line_height

        if self.finished() and int(self.blink * 2) % 2 == 0:
            x = self.rect.right - 36
            y = self.rect.bottom - 30
            pygame.draw.polygon(surface, (240, 240, 240), [(x, y), (x + 16, y), (x + 8, y + 12)])


def get_sprite(speaker: str, height: int) -> pygame.Surface:
    key = (speaker, height)
    if key not in sprite_cache:
        sprite_cache[key] = assets.scale_image(SPRITES[speaker], height, height)
    return sprite_cache[key]


class VNScene:
    def __init__(self, scene_name: str) -> None:
        scene = SCENES[scene_name]
        self.background_name = scene["bg"]
        self.lines = scene["lines"]
        self.tykes = None
        if scene.get("tykes"):
            self.tykes = TykeCrowd(10, 450, 650)
        self.cast = scene["cast"]
        self.partner = self.last_other()
        self.index = 0
        self.speaker = None
        self.done = False
        self.skip_timer = 0.0
        self.box = TextBox((60, 515, 1160, 175), 30)
        self.show_line()

    def show_line(self) -> None:
        line = self.lines[self.index]
        self.speaker = line[0]
        if len(line) > 2 and line[2] is not None:
            self.cast = line[2]
            self.partner = self.last_other()
        if self.speaker and self.speaker != "MC" and self.speaker in self.cast:
            self.partner = self.speaker
        name = None
        if self.speaker:
            name = speaker_name(self.speaker)
        self.box.set_line(name, fill_name(line[1]))
        if len(line) > 3:
            assets.play_sound(line[3])

    def advance(self) -> None:
        if not self.box.finished():
            self.box.finish()
            return
        self.index += 1
        if self.index >= len(self.lines):
            self.done = True
        else:
            self.show_line()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_z, pygame.K_j, pygame.K_RETURN, pygame.K_SPACE):
                self.advance()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.advance()

    def update(self, dt: float) -> None:
        holding_ctrl = pygame.key.get_mods() & pygame.KMOD_CTRL
        self.box.update(dt, holding_ctrl)
        if self.tykes:
            self.tykes.update(dt)
        if holding_ctrl and self.box.finished():
            self.skip_timer += dt
            if self.skip_timer > 0.1:
                self.skip_timer = 0.0
                self.advance()

    def draw(self, screen: pygame.Surface) -> None:
        screen.blit(assets.load_background(self.background_name), (0, 0))
        if self.tykes:
            self.tykes.draw(screen)
        self.draw_characters(screen)
        self.box.draw(screen)

    def last_other(self) -> str:
        others = [who for who in self.cast if who != "MC"]
        if others:
            return others[-1]
        return None

    def draw_characters(self, screen: pygame.Surface) -> None:
        shown = []
        if "MC" in self.cast:
            shown.append(("MC", 320))
        if self.partner:
            shown.append((self.partner, 960))
        for who, center in shown:
            size = 540
            if who == self.speaker:
                size = 590
            sprite = get_sprite(who, size)
            screen.blit(sprite, (center - size / 2, assets.SCREEN_H + 40 - size))
