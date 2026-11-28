from __future__ import annotations

from pathlib import Path

import pygame

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
MUSIC_DIR = BASE_DIR / "music"
SOUND_DIR = BASE_DIR / "sounds"
FONT_PATH = BASE_DIR / "fonts" / "DFPPOPCorn-W12.ttf"

SCREEN_W = 1280
SCREEN_H = 720

MUSIC_LEVEL = 0.7
SOUND_LEVEL = 0.7
volume = 1.0
audio_paused = False

images = {}
backgrounds = {}
fonts = {}
current_music = None
pending_music = None
sounds = {}


def load_image(name: str) -> pygame.Surface:
    if name not in images:
        path = IMAGE_DIR / name
        images[name] = pygame.image.load(path).convert_alpha()
    return images[name]


def scale_image(name: str, width: int, height: int) -> pygame.Surface:
    return pygame.transform.smoothscale(load_image(name), (width, height))


def load_background(name: str) -> pygame.Surface:
    if name in backgrounds:
        return backgrounds[name]
    path = IMAGE_DIR / name
    photo = pygame.image.load(path).convert()
    scale = max(SCREEN_W / photo.get_width(), SCREEN_H / photo.get_height())
    size = (int(photo.get_width() * scale) + 1, int(photo.get_height() * scale) + 1)
    photo = pygame.transform.smoothscale(photo, size)
    cropped = pygame.Surface((SCREEN_W, SCREEN_H))
    cropped.blit(photo, ((SCREEN_W - size[0]) // 2, (SCREEN_H - size[1]) // 2))
    backgrounds[name] = cropped
    return cropped


def make_gray(image: pygame.Surface) -> pygame.Surface:
    gray = image.copy()
    for x in range(gray.get_width()):
        for y in range(gray.get_height()):
            r, g, b, a = gray.get_at((x, y))
            value = int(r * 0.3 + g * 0.55 + b * 0.15) // 2 + 40
            gray.set_at((x, y), (value, value, value, a))
    return gray


def get_font(size, italic=False) -> pygame.font.Font:
    key = (size, italic)
    if key not in fonts:
        font = pygame.font.Font(FONT_PATH, size)
        font.set_italic(italic)
        fonts[key] = font
    return fonts[key]


def find_file(folder: Path, name: str, extensions: tuple[str, ...]) -> Path | None:
    return next((path for ext in extensions if (path := folder / f"{name}{ext}").exists()), None)


def play_music(name: str) -> None:
    global current_music, pending_music
    if name == current_music or not pygame.mixer.get_init():
        return
    current_music = name
    pending_music = name
    if pygame.mixer.music.get_busy():
        pygame.mixer.music.fadeout(700)
    else:
        start_pending_music()


def stop_music() -> None:
    global current_music, pending_music
    current_music = None
    pending_music = None
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()


def update_music() -> None:
    if audio_paused:
        return
    if pending_music is not None and pygame.mixer.get_init() and not pygame.mixer.music.get_busy():
        start_pending_music()


def start_pending_music() -> None:
    global pending_music
    name = pending_music
    pending_music = None
    if name is None:
        return
    path = find_file(MUSIC_DIR, name, (".mp3", ".ogg", ".wav"))
    if not path:
        return
    intro = find_file(MUSIC_DIR, f"{name}_intro", (".mp3", ".ogg", ".wav"))
    pygame.mixer.music.set_volume(MUSIC_LEVEL * volume)
    if intro:
        pygame.mixer.music.load(intro)
        pygame.mixer.music.play(0, fade_ms=1200)
        pygame.mixer.music.queue(str(path), loops=-1)
    else:
        pygame.mixer.music.load(path)
        pygame.mixer.music.play(-1, fade_ms=1200)


def set_volume(value: float) -> None:
    global volume
    volume = max(0.0, min(1.0, value))
    if not pygame.mixer.get_init():
        return
    pygame.mixer.music.set_volume(MUSIC_LEVEL * volume)
    for sound in sounds.values():
        if sound:
            sound.set_volume(SOUND_LEVEL * volume)


def pause_audio() -> None:
    global audio_paused
    if pygame.mixer.get_init():
        pygame.mixer.music.pause()
        pygame.mixer.pause()
    audio_paused = True


def resume_audio() -> None:
    global audio_paused
    audio_paused = False
    if pygame.mixer.get_init():
        pygame.mixer.music.unpause()
        pygame.mixer.unpause()


def play_sound(name: str) -> None:
    if not pygame.mixer.get_init():
        return
    if name not in sounds:
        path = find_file(SOUND_DIR, name, (".wav", ".ogg", ".mp3"))
        sounds[name] = pygame.mixer.Sound(path) if path else None
        if sounds[name]:
            sounds[name].set_volume(SOUND_LEVEL * volume)
    if sounds[name]:
        sounds[name].play()
