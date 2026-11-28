from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pygame

os.environ["SDL_RENDER_SCALE_QUALITY"] = "linear"

import assets
import game
from game import Level
from story import SCENES, player
from tykes import TykeCrowd
from vn import VNScene, draw_shadowed_text, get_sprite

SETTINGS_PATH = Path.home() / ".driving_game" / "settings.json"
DISPLAY_MODES = ["Fullscreen", "Exclusive Fullscreen", "Windowed", "Borderless Windowed"]

OST_TRACKS = [
    ("Insert Coin (Menu)", "ost_menu"),
    ("Midlife Anomaly (Prologue)", "ost_prologue"),
    ("Awkward Silence (Visual Novel)", "ost_vn"),
    ("Theme of Fat Running Man", "ost_race"),
    ("Undertow Fanfare (Subaru)", "ost_boss_subaru"),
    ("Stop Calling Me Babe (XJ)", "ost_boss_xj"),
    ("Pull Over (Cruiser)", "ost_boss_cruiser"),
    ("Don't be a Tsundere", "ost_vn_xj"),
    ("Red and Blue in the Rearview", "ost_vn_cruiser"),
    ("Prologue Reprise (Ending)", "ost_ending"),
]

STORY = [
    ("vn", "prologue"),
    ("vn", "subaru_intro"),
    ("level", 1),
    ("vn", "subaru_outcome"),
    ("vn", "xj_intro"),
    ("level", 2),
    ("vn", "xj_outcome"),
    ("vn", "cruiser_intro"),
    ("level", 3),
    ("vn", "cruiser_outcome"),
    ("vn", "ending"),
    ("end", None),
]


def load_settings() -> dict:
    settings = {
        "display": "Fullscreen",
        "name": "MC",
        "show_hitbox": False,
        "volume": 1.0,
        "difficulty": "Hard",
    }
    try:
        settings.update(json.loads(SETTINGS_PATH.read_text()))
    except (OSError, ValueError):
        pass
    if settings["display"] not in DISPLAY_MODES:
        settings["display"] = "Fullscreen"
    if settings["difficulty"] not in game.DIFFICULTIES:
        settings["difficulty"] = "Hard"
    if not isinstance(settings["volume"], (int, float)):
        settings["volume"] = 1.0
    settings["volume"] = max(0.0, min(1.0, settings["volume"]))
    return settings


def save_settings(settings) -> None:
    try:
        SETTINGS_PATH.parent.mkdir(exist_ok=True)
        SETTINGS_PATH.write_text(json.dumps(settings))
    except OSError:
        pass


def set_display(mode: str) -> pygame.Surface:
    size = (assets.SCREEN_W, assets.SCREEN_H)
    flags = {
        "Fullscreen": pygame.SCALED | pygame.FULLSCREEN,
        "Exclusive Fullscreen": pygame.FULLSCREEN,
        "Windowed": pygame.SCALED | pygame.RESIZABLE,
        "Borderless Windowed": pygame.SCALED | pygame.NOFRAME,
    }[mode]
    pygame.display.quit()
    pygame.display.set_icon(pygame.image.load(assets.IMAGE_DIR / "icon.png"))
    pygame.display.init()
    try:
        screen = pygame.display.set_mode(size, flags)
    except pygame.error:
        pygame.display.quit()
        pygame.display.init()
        screen = pygame.display.set_mode(size, pygame.SCALED | pygame.RESIZABLE)
    pygame.display.set_caption("Driving Game")
    return screen


DIFFICULTY_ORDER = ["Hard", "Medium", "Easy"]
DIFFICULTY_COLORS = {
    "Hard": ((200, 30, 40), (255, 95, 95)),
    "Medium": ((165, 120, 0), (255, 215, 70)),
    "Easy": ((25, 140, 50), (110, 235, 130)),
}


class Menu:
    def __init__(
        self,
        labels: list[str],
        x: float,
        y: float,
        spacing: float = 66,
        width: int = 480,
        height: int = 56,
        font_size: int = 40,
        visible_rows: int | None = None,
        label_colors: list[tuple[tuple[int, int, int], tuple[int, int, int]]] | None = None,
    ) -> None:
        self.label_colors = label_colors
        self.labels = labels
        self.visible_rows = visible_rows or len(labels)
        self.scroll = 0
        self.height = height
        self.font_size = font_size
        self.x = x
        self.y = y
        self.spacing = spacing
        self.width = width
        self.selected = 0

    def item_rect(self, index: int) -> pygame.Rect:
        return pygame.Rect(self.x, self.y + (index - self.scroll) * self.spacing, self.width, self.height)

    def shown_indices(self) -> range:
        return range(self.scroll, min(self.scroll + self.visible_rows, len(self.labels)))

    def keep_selection_visible(self) -> None:
        self.scroll = min(self.scroll, self.selected)
        self.scroll = max(self.scroll, self.selected - self.visible_rows + 1)

    def scroll_by(self, rows: int) -> None:
        most = max(0, len(self.labels) - self.visible_rows)
        self.scroll = max(0, min(most, self.scroll + rows))

    def handle_event(self, event: pygame.event.Event) -> int | None:
        before = self.selected
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.labels)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.labels)
            elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_j, pygame.K_SPACE):
                assets.play_sound("menu_select")
                return self.selected
            self.keep_selection_visible()
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_by(-event.y)
        if event.type == pygame.MOUSEMOTION:
            for i in self.shown_indices():
                if self.item_rect(i).collidepoint(event.pos):
                    self.selected = i
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in self.shown_indices():
                if self.item_rect(i).collidepoint(event.pos):
                    self.selected = i
                    assets.play_sound("menu_select")
                    return i
        if self.selected != before:
            assets.play_sound("menu_move")
        return None

    def draw(self, screen: pygame.Surface) -> None:
        font = assets.get_font(self.font_size)
        text_y = (self.height - font.get_linesize()) // 2
        for i in self.shown_indices():
            label = self.labels[i]
            rect = self.item_rect(i)
            chosen = i == self.selected
            background, color = ((235, 235, 240), (30, 30, 40)) if chosen else ((40, 40, 50), (225, 225, 235))
            if self.label_colors:
                color = self.label_colors[i][0 if chosen else 1]
            pygame.draw.rect(screen, background, rect, border_radius=10)
            draw_shadowed_text(screen, font, label, color, rect.x + 24, rect.y + text_y)
        self.draw_scrollbar(screen)

    def draw_scrollbar(self, screen: pygame.Surface) -> None:
        if self.visible_rows >= len(self.labels):
            return
        track_height = (self.visible_rows - 1) * self.spacing + self.height
        track = pygame.Rect(self.x + self.width + 14, self.y, 10, track_height)
        pygame.draw.rect(screen, (40, 40, 50), track, border_radius=5)
        thumb_height = track_height * self.visible_rows / len(self.labels)
        thumb_top = track.y + track_height * self.scroll / len(self.labels)
        pygame.draw.rect(
            screen, (235, 235, 240), (track.x, thumb_top, track.width, thumb_height), border_radius=5
        )


class App:
    def __init__(self) -> None:
        pygame.mixer.pre_init(44100, -16, 2, 1024)
        pygame.init()
        self.settings = load_settings()
        self.screen = set_display(self.settings["display"])
        self.clock = pygame.time.Clock()
        self.show_loading()

        self.state = "title"
        self.vn = None
        self.level = None
        self.story_index = 0
        self.paused = False
        self.options_open = False
        self.end_time = 0.0
        self.end_tykes = None
        self.name_text = ""
        self.fade_alpha = 0.0
        self.fade_dir = 0
        self.pending = None

        self.title_menu = Menu(["Start Game", "Soundtrack", "Options", "Quit"], 80, 320, spacing=62)
        self.ost_menu = Menu(
            [title for title, _ in OST_TRACKS] + ["Back"], 80, 200, width=760, spacing=62, visible_rows=5
        )
        self.ost_playing = None
        self.debug_entries = self.make_debug_entries()
        self.debug_menu = Menu(
            [label for label, _ in self.debug_entries], 80, 22, spacing=38, width=520, height=34, font_size=26
        )
        self.options_menu = Menu(["", "", "Volume", "Back"], 80, 300, width=720)
        self.dragging_volume = False
        self.difficulty_menu = Menu(
            DIFFICULTY_ORDER,
            80,
            330,
            width=420,
            label_colors=[DIFFICULTY_COLORS[name] for name in DIFFICULTY_ORDER],
        )
        self.pause_menu = Menu(["Resume", "Options", "Quit to Title"], 400, 280)
        self.game_over_menu = Menu(["Retry", "Quit to Title"], 400, 380)
        self.update_option_labels()
        game.options["show_hitbox"] = self.settings["show_hitbox"]
        game.options["difficulty"] = self.settings["difficulty"]
        assets.set_volume(self.settings["volume"])
        assets.play_music("menu")

    def show_loading(self) -> None:
        self.screen.fill((10, 10, 16))
        text = assets.get_font(40).render("Loading...", True, (230, 230, 240))
        self.screen.blit(text, text.get_rect(center=(assets.SCREEN_W // 2, assets.SCREEN_H // 2)))
        pygame.display.flip()
        for name in (
            "bg_tokyo_vn.jpg",
            "bg_prologue_vn.jpg",
            "bg_gas_station_vn.jpg",
            "bg_outside_cop_chase_vn.jpg",
        ):
            assets.load_background(name)
            pygame.event.pump()

    def change_screen(self, action) -> None:
        if self.pending is None:
            self.pending = action
            self.fade_dir = 1

    def go_to(self, state: str) -> None:
        self.change_screen(lambda: setattr(self, "state", state))

    def update_fade(self, dt: float) -> None:
        if self.fade_dir == 1:
            self.fade_alpha += 255 * dt / 0.35
            if self.fade_alpha >= 255:
                self.fade_alpha = 255
                self.pending()
                self.pending = None
                self.fade_dir = -1
        elif self.fade_dir == -1:
            self.fade_alpha -= 255 * dt / 0.35
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.fade_dir = 0

    def start_new_game(self) -> None:
        self.story_index = 0
        self.begin_step()

    def next_step(self) -> None:
        self.story_index += 1
        self.begin_step()

    def begin_step(self) -> None:
        kind, value = STORY[self.story_index]
        self.set_paused(False)
        if kind == "vn":
            self.vn = VNScene(value)
            assets.play_music(SCENES[value]["music"])
            self.state = "vn"
            pygame.mouse.set_visible(True)
        elif kind == "level":
            self.level = Level(value)
            self.state = "level"
            pygame.mouse.set_visible(False)
        else:
            self.end_time = 0.0
            self.end_tykes = TykeCrowd(12, 560, 670)
            self.state = "end"

    def go_to_title(self) -> None:
        self.state = "title"
        self.set_paused(False)
        self.options_open = False
        pygame.mouse.set_visible(True)
        assets.play_music("menu")

    def retry_level(self) -> None:
        number = self.level.number
        self.level = Level(number, after_aura=self.level.reached_aura)
        self.state = "level"
        pygame.mouse.set_visible(False)

    def make_debug_entries(self):
        entries = []
        for index, (kind, value) in enumerate(STORY):
            if kind == "vn":
                entries.append((f"Scene: {value}", (index, {})))
            elif kind == "level":
                entries.append((f"Level {value}: full", (index, {})))
                entries.append((f"Level {value}: boss only", (index, {"start_at_boss": True})))
            else:
                entries.append(("The end screen", (index, {})))
        entries.append(("Cruiser: after the super form", (STORY.index(("level", 3)), {"after_aura": True})))
        entries.append(("Back", None))
        return entries

    def start_debug_entry(self, entry) -> None:
        index, level_options = entry
        self.story_index = index
        if level_options:
            number = STORY[index][1]
            self.level = Level(number, **level_options)
            self.set_paused(False)
            self.state = "level"
            pygame.mouse.set_visible(False)
        else:
            self.begin_step()

    def handle_debug_event(self, event: pygame.event.Event) -> None:
        if self.is_escape(event):
            self.go_to("title")
            return
        chosen = self.debug_menu.handle_event(event)
        if chosen is None:
            return
        entry = self.debug_entries[chosen][1]
        if entry is None:
            self.go_to("title")
        else:
            self.change_screen(lambda: self.start_debug_entry(entry))

    def handle_ost_event(self, event: pygame.event.Event) -> None:
        if self.is_escape(event):
            self.change_screen(self.close_ost)
            return
        chosen = self.ost_menu.handle_event(event)
        if chosen is None:
            return
        if chosen == len(OST_TRACKS):
            self.change_screen(self.close_ost)
        else:
            self.ost_playing = chosen
            assets.play_music(OST_TRACKS[chosen][1])

    def close_ost(self) -> None:
        self.state = "title"
        self.ost_playing = None
        assets.play_music("menu")

    def update_option_labels(self) -> None:
        self.options_menu.labels[0] = f"Display: < {self.settings['display']} >"
        hitbox = "On" if self.settings["show_hitbox"] else "Off"
        self.options_menu.labels[1] = f"Show hitbox: < {hitbox} >"

    def volume_bar_rect(self) -> pygame.Rect:
        row = self.options_menu.item_rect(2)
        return pygame.Rect(row.x + 190, row.centery - 9, 300, 18)

    def change_volume(self, value: float) -> None:
        value = round(max(0.0, min(1.0, value)) * 20) / 20
        if value == self.settings["volume"]:
            return
        self.settings["volume"] = value
        assets.set_volume(value)
        save_settings(self.settings)
        assets.play_sound("menu_move")

    def handle_volume_mouse(self, event: pygame.event.Event) -> None:
        bar = self.volume_bar_rect()
        grab_area = bar.inflate(24, 30)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and grab_area.collidepoint(event.pos):
            self.dragging_volume = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging_volume = False
        if self.dragging_volume and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
            self.change_volume((event.pos[0] - bar.x) / bar.width)

    def change_display(self, step) -> None:
        index = DISPLAY_MODES.index(self.settings["display"])
        self.settings["display"] = DISPLAY_MODES[(index + step) % len(DISPLAY_MODES)]
        self.screen = set_display(self.settings["display"])
        save_settings(self.settings)
        self.update_option_labels()

    def toggle_hitbox(self) -> None:
        self.settings["show_hitbox"] = not self.settings["show_hitbox"]
        game.options["show_hitbox"] = self.settings["show_hitbox"]
        save_settings(self.settings)
        self.update_option_labels()

    def handle_options_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.options_open = False
                return
            sideways = event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d)
            if self.options_menu.selected == 0:
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    self.change_display(-1)
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.change_display(1)
            elif self.options_menu.selected == 1 and sideways:
                self.toggle_hitbox()
            elif self.options_menu.selected == 2:
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    self.change_volume(self.settings["volume"] - 0.05)
                if event.key in (pygame.K_RIGHT, pygame.K_d):
                    self.change_volume(self.settings["volume"] + 0.05)
        self.handle_volume_mouse(event)
        chosen = self.options_menu.handle_event(event)
        if chosen == 0:
            self.change_display(1)
        elif chosen == 1:
            self.toggle_hitbox()
        elif chosen == 3:
            self.options_open = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if self.fade_dir == 1:
            return

        if self.options_open:
            self.handle_options_event(event)
            return

        if self.state == "title":
            self.handle_title_event(event)
        elif self.state == "name":
            self.handle_name_event(event)
        elif self.state == "difficulty":
            self.handle_difficulty_event(event)
        elif self.state == "debug":
            self.handle_debug_event(event)
        elif self.state == "ost":
            self.handle_ost_event(event)
        elif self.paused:
            self.handle_pause_event(event)
        elif self.state == "vn":
            if self.is_escape(event):
                self.set_paused(True)
            else:
                self.vn.handle_event(event)
        elif self.state == "level":
            if self.is_escape(event):
                self.set_paused(True)
                pygame.mouse.set_visible(True)
            else:
                self.level.handle_event(event)
        elif self.state == "gameover":
            self.handle_game_over_event(event)
        elif self.state == "end":
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN) and self.end_time > 3:
                self.change_screen(self.go_to_title)

    def is_escape(self, event: pygame.event.Event) -> bool:
        return event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE

    def handle_title_event(self, event: pygame.event.Event) -> None:
        chosen = self.title_menu.handle_event(event)
        if chosen == 0:
            self.difficulty_menu.selected = DIFFICULTY_ORDER.index(self.settings["difficulty"])
            self.go_to("difficulty")
        elif chosen == 1:
            self.go_to("ost")
        elif chosen == 2:
            self.options_open = True
        elif chosen == 3:
            pygame.quit()
            sys.exit()

    def handle_name_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.go_to("difficulty")
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            name = self.name_text.strip() or "MC"
            if name.upper() == "DEBUG":
                assets.play_sound("menu_select")
                self.go_to("debug")
                return
            player["name"] = name
            self.settings["name"] = name
            save_settings(self.settings)
            assets.play_sound("menu_select")
            self.change_screen(self.start_new_game)
        elif event.key == pygame.K_BACKSPACE:
            self.name_text = self.name_text[:-1]
        elif event.unicode and event.unicode.isprintable() and len(self.name_text) < 12:
            self.name_text += event.unicode

    def handle_difficulty_event(self, event: pygame.event.Event) -> None:
        if self.is_escape(event):
            self.go_to("title")
            return
        chosen = self.difficulty_menu.handle_event(event)
        if chosen is not None:
            self.settings["difficulty"] = DIFFICULTY_ORDER[chosen]
            game.options["difficulty"] = self.settings["difficulty"]
            save_settings(self.settings)
            self.name_text = self.settings["name"]
            self.go_to("name")

    def handle_pause_event(self, event: pygame.event.Event) -> None:
        if self.is_escape(event):
            self.resume()
            return
        chosen = self.pause_menu.handle_event(event)
        if chosen == 0:
            self.resume()
        elif chosen == 1:
            self.options_open = True
        elif chosen == 2:
            self.change_screen(self.go_to_title)

    def set_paused(self, paused: bool) -> None:
        if paused == self.paused:
            return
        self.paused = paused
        if paused:
            assets.pause_audio()
        else:
            assets.resume_audio()

    def resume(self) -> None:
        self.set_paused(False)
        if self.state == "level":
            pygame.mouse.set_visible(False)

    def handle_game_over_event(self, event: pygame.event.Event) -> None:
        chosen = self.game_over_menu.handle_event(event)
        if chosen == 0:
            self.change_screen(self.retry_level)
        elif chosen == 1:
            self.change_screen(self.go_to_title)

    def update(self, dt: float) -> None:
        self.update_fade(dt)
        if self.options_open or self.paused or self.state in ("title", "name", "difficulty", "debug", "ost"):
            return
        if self.state == "vn":
            self.vn.update(dt)
            if self.vn.done:
                self.change_screen(self.next_step)
        elif self.state == "level":
            self.level.update(dt)
            if self.level.finished:
                self.change_screen(self.next_step)
            elif self.level.game_over:
                self.state = "gameover"
                assets.play_sound("game_over")
                pygame.mouse.set_visible(True)
        elif self.state == "end":
            self.end_time += dt
            self.end_tykes.update(dt)

    def draw(self) -> None:
        screen = self.screen
        if self.state == "title":
            self.draw_title(screen)
        elif self.state == "name":
            self.draw_name_entry(screen)
        elif self.state == "difficulty":
            self.draw_difficulty(screen)
        elif self.state == "debug":
            self.draw_debug(screen)
        elif self.state == "ost":
            self.draw_ost(screen)
        elif self.state == "vn":
            self.vn.draw(screen)
        elif self.state in ("level", "gameover"):
            self.level.draw(screen)
        elif self.state == "end":
            self.draw_end(screen)

        if self.state == "gameover":
            self.draw_game_over(screen)
        if self.paused and not self.options_open:
            self.draw_pause(screen)
        if self.options_open:
            self.draw_options(screen)
        if self.fade_alpha > 0:
            fade = pygame.Surface(screen.get_size())
            fade.set_alpha(int(self.fade_alpha))
            screen.blit(fade, (0, 0))

    def dim(self, screen: pygame.Surface, amount: float) -> None:
        shade = pygame.Surface(screen.get_size())
        shade.set_alpha(amount)
        screen.blit(shade, (0, 0))

    def draw_title_backdrop(self, screen: pygame.Surface) -> None:
        screen.blit(assets.load_background("bg_tokyo_vn.jpg"), (0, 0))
        self.dim(screen, 120)
        sprite = get_sprite("MC", 720)
        screen.blit(sprite, (880 - 360, assets.SCREEN_H - 720 + 30))

    def draw_title(self, screen: pygame.Surface) -> None:
        self.draw_title_backdrop(screen)

        card = pygame.Rect(60, 50, 760, 215)
        pygame.draw.rect(screen, (250, 250, 252), card, border_radius=18)
        pygame.draw.rect(screen, (30, 30, 40), card, 4, border_radius=18)
        title = assets.get_font(104).render("Driving Game", True, (0, 0, 0))
        screen.blit(title, title.get_rect(center=(card.centerx, card.y + 88)))
        subtitle = assets.get_font(44).render("Winner's Claim", True, (0, 0, 0))
        screen.blit(subtitle, subtitle.get_rect(center=(card.centerx, card.y + 172)))
        self.title_menu.draw(screen)
        credit = assets.get_font(18).render(
            "Font: DFPPOPCorn-W12 from onlinewebfonts.com, CC BY 4.0", True, (170, 170, 185)
        )
        screen.blit(credit, (20, assets.SCREEN_H - 30))

    def draw_name_entry(self, screen: pygame.Surface) -> None:
        screen.blit(assets.load_background("bg_tokyo_vn.jpg"), (0, 0))
        self.dim(screen, 160)
        heading = assets.get_font(64).render("What should we call you?", True, (255, 255, 255))
        screen.blit(heading, heading.get_rect(center=(assets.SCREEN_W // 2, 220)))

        box = pygame.Rect(0, 0, 720, 90)
        box.center = (assets.SCREEN_W // 2, 340)
        pygame.draw.rect(screen, (245, 245, 248), box, border_radius=14)
        pygame.draw.rect(screen, (30, 30, 40), box, 4, border_radius=14)
        font = assets.get_font(50)
        text = font.render(self.name_text, True, (20, 20, 30))
        screen.blit(text, (box.x + 28, box.centery - text.get_height() // 2))
        if pygame.time.get_ticks() // 500 % 2 == 0:
            cursor_x = box.x + 32 + text.get_width()
            pygame.draw.rect(screen, (20, 20, 30), (cursor_x, box.y + 22, 4, 46))

        hint = assets.get_font(28).render("Press Enter to begin, or Esc to go back", True, (210, 210, 225))
        screen.blit(hint, hint.get_rect(center=(assets.SCREEN_W // 2, 430)))
        note = assets.get_font(24, italic=True).render(
            "This is the name the story will use for you (up to 12 letters)", True, (170, 170, 190)
        )
        screen.blit(note, note.get_rect(center=(assets.SCREEN_W // 2, 475)))

    def draw_difficulty(self, screen: pygame.Surface) -> None:
        screen.blit(assets.load_background("bg_tokyo_vn.jpg"), (0, 0))
        self.dim(screen, 160)
        heading = assets.get_font(64).render("Choose a difficulty", True, (255, 255, 255))
        screen.blit(heading, (80, 170))
        self.difficulty_menu.draw(screen)
        descriptions = {
            "Easy": "3 hearts. Getting hit only costs you 1 gas can.",
            "Medium": "3 hearts. Getting hit costs you all your gas.",
            "Hard": "2 hearts. Getting hit costs you all your gas.",
        }
        name = DIFFICULTY_ORDER[self.difficulty_menu.selected]
        text = assets.get_font(30).render(descriptions[name], True, (225, 225, 235))
        screen.blit(text, (80, 560))
        hint = assets.get_font(24, italic=True).render("Esc to go back", True, (170, 170, 190))
        screen.blit(hint, (80, 620))

    def draw_debug(self, screen: pygame.Surface) -> None:
        screen.blit(assets.load_background("bg_tokyo_vn.jpg"), (0, 0))
        self.dim(screen, 190)
        self.debug_menu.draw(screen)
        font = assets.get_font(28)
        screen.blit(font.render("Debug menu", True, (255, 255, 255)), (680, 24))
        screen.blit(font.render("Pick anything to jump there", True, (200, 200, 215)), (680, 64))
        screen.blit(font.render("Esc goes back", True, (200, 200, 215)), (680, 100))

    def draw_ost(self, screen: pygame.Surface) -> None:
        screen.blit(assets.load_background("bg_tokyo_vn.jpg"), (0, 0))
        self.dim(screen, 170)
        heading = assets.get_font(64).render("Soundtrack", True, (255, 255, 255))
        screen.blit(heading, (80, 90))
        self.ost_menu.draw(screen)
        if self.ost_playing is not None:
            text = f"Now playing: {OST_TRACKS[self.ost_playing][0]}"
        else:
            text = "Pick a track to listen"
        now = assets.get_font(30).render(text, True, (170, 235, 120))
        screen.blit(now, (80, 560))
        hint = assets.get_font(24).render(
            "Arrow keys or mouse wheel to scroll, Esc to go back", True, (200, 200, 215)
        )
        screen.blit(hint, (80, 620))

    def draw_options(self, screen: pygame.Surface) -> None:
        if self.state == "title":
            self.draw_title_backdrop(screen)
        self.dim(screen, 150 if self.state == "title" else 215)
        heading = assets.get_font(64).render("Options", True, (255, 255, 255))
        screen.blit(heading, (80, 190))
        self.options_menu.draw(screen)
        self.draw_volume_bar(screen)
        hint = assets.get_font(26).render(
            "Left and right (or Enter) change the selected option", True, (200, 200, 215)
        )
        screen.blit(hint, (80, 600))

    def draw_volume_bar(self, screen: pygame.Surface) -> None:
        bar = self.volume_bar_rect()
        volume = self.settings["volume"]
        selected = self.options_menu.selected == 2
        pygame.draw.rect(screen, (70, 70, 85), bar, border_radius=9)
        if volume > 0:
            fill = pygame.Rect(bar.x, bar.y, max(18, bar.width * volume), bar.height)
            pygame.draw.rect(screen, (120, 220, 70), fill, border_radius=9)
        pygame.draw.rect(screen, (30, 30, 40), bar, 2, border_radius=9)
        knob_x = bar.x + bar.width * volume
        pygame.draw.circle(screen, (250, 250, 252), (knob_x, bar.centery), 14)
        pygame.draw.circle(screen, (30, 30, 40), (knob_x, bar.centery), 14, 3)
        color = (30, 30, 40) if selected else (225, 225, 235)
        percent = assets.get_font(34).render(f"{round(volume * 100)}%", True, color)
        row = self.options_menu.item_rect(2)
        screen.blit(percent, (row.right - 24 - percent.get_width(), row.centery - percent.get_height() // 2))

    def draw_pause(self, screen: pygame.Surface) -> None:
        self.dim(screen, 150)
        heading = assets.get_font(64).render("Paused", True, (255, 255, 255))
        screen.blit(heading, heading.get_rect(center=(assets.SCREEN_W // 2 - 160, 200)))
        self.pause_menu.draw(screen)

    def draw_game_over(self, screen: pygame.Surface) -> None:
        heading = assets.get_font(96).render("GAME OVER", True, (235, 60, 60))
        screen.blit(heading, heading.get_rect(center=(assets.SCREEN_W // 2 - 100, 250)))
        self.game_over_menu.draw(screen)

    def draw_end(self, screen: pygame.Surface) -> None:
        screen.fill((0, 0, 0))
        amount = min(1.0, self.end_time / 1.5)
        text = assets.get_font(110).render("THE END.", True, (255, 255, 255))
        text.set_alpha(int(255 * amount))
        screen.blit(text, text.get_rect(center=(assets.SCREEN_W // 2, assets.SCREEN_H // 2 - 60)))
        self.end_tykes.draw(screen)
        if self.end_time > 3:
            hint = assets.get_font(28).render("press any key", True, (150, 150, 160))
            screen.blit(hint, hint.get_rect(center=(assets.SCREEN_W // 2, assets.SCREEN_H - 80)))

    def run(self) -> None:
        while True:
            dt = min(self.clock.tick(60) / 1000, 1 / 30)
            assets.update_music()
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.draw()
            pygame.display.flip()


if __name__ == "__main__":
    App().run()
