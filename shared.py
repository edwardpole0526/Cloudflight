"""Shared configuration, cached artwork, fonts, scoreboard and UI utilities."""
from __future__ import annotations

import math
import random
import json
import os
from pathlib import Path

import pygame

pygame.init()

WIDTH, HEIGHT = 800, 600
FPS = 60
WHITE = (255, 255, 255)
GRAVITY = 1900.0
JUMP_SPEED = -760.0
MOVE_SPEED = 320.0
PLAYER_SIZE = (50, 50)
PLATFORM_WIDTH = 154
PLATFORM_HEIGHT = 25
POWERUP_SPAWN_RATE = 0.08  # 8% of newly generated clouds
COIN_SPAWN_RATE = 0.55  # Coins on around half of newly generated clouds
SHOP_PRICES = {"cap": 3, "crown": 7, "halo": 10}
# Each counter has one charge. Once triggered, protection lasts for that disaster event.
COUNTER_ITEMS = {
    "umbrella": ("Umbrella", "meteor", 14, "Blocks one meteor shower"),
    "boat": ("Boat", "rain", 14, "Floats through one flood"),
    "rod": ("Lightning Rod", "lightning", 12, "Blocks one lightning/charged strike"),
    "coat": ("Jacket", "snow", 10, "Blocks one snowstorm"),
    "shoes": ("Suction Shoes", "wind", 10, "Blocks one wind event"),
    "binoculars": ("Binoculars", "fog", 10, "Clears one fog event"),
    "racket": ("Tennis Racket", "star", 12, "Automatically deflects one nearby star"),
    "whistle": ("Bird Whistle", "bird", 12, "Tame a bird to block the next bird"),
}
COUNTER_DROP_RATE = 0.012  # Only 1.2% of newly generated clouds.
# Multiplayer-only collectible combat equipment. Super rare on each cloud.
MULTI_GUN_DROP_CHANCE = 0.014
MULTI_VEST_DROP_CHANCE = 0.008
MULTI_BULLET_SPEED = 690.0
MULTI_BULLET_LIFETIME = 1.5
MULTI_GUN_AMMO = 3


STORM_DISAPPEAR_DELAY = 0.65
STORM_RESPAWN_DELAY = 3.0
# Charged clouds warn the player after landing on the cloud directly below.
CHARGED_CLOUD_SPAWN_CHANCE = 0.12
CHARGED_WARNING_DURATION = 2.5
CHARGED_STRIKE_DURATION = 0.5
ROCKET_LAUNCH_SPEED = -1650.0
BIRD_SPEED_MIN = 180
BIRD_SPEED_MAX = 255
PLANE_SCORE_PENALTY = 250
BIRD_KNOCKBACK_SPEED = 750.0
BIRD_KNOCKBACK_DURATION = 0.38
PLANE_SPAWN_INTERVAL = (10.0, 16.0)
STAR_SPAWN_INTERVAL = (14.0, 22.0)
# A warning precedes each ten-second meteor shower.
METEOR_SHOWER_INTERVAL = (28.0, 42.0)
METEOR_WARNING_DURATION = 2.0
METEOR_SHOWER_DURATION = 10.0
METEOR_SPAWN_INTERVAL = (0.34, 0.62)
WEATHER_BREAK_INTERVAL = (7.0, 12.0)  # Time between new disaster starts
RAIN_DURATION = 12.0
SNOW_DURATION = 12.0
RAIN_MAX_FLOOD_HEIGHT = 235
SNOW_MOVE_MULTIPLIER = 0.35
# Lightning strikes ONE marked vertical lane. The warning gives you time to dodge.
LIGHTNING_WARNING_DURATION = 1.8
LIGHTNING_STRIKE_DURATION = 0.45
LIGHTNING_STRIKE_WIDTH = 38
# Fog takes over the former lightning visibility effect.
FOG_DURATION = 4.5
FOG_OPACITY = 238
# A mild breeze from the right gently pushes the character to the left.
WIND_DURATION = 7.0
WIND_PUSH_SPEED = 70.0  # pixels/second; ordinary movement is 320 pixels/second
BASE_DIR = Path(__file__).resolve().parent
LEADERBOARD_FILE = BASE_DIR / "cloudflight_leaderboard.json"

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cloudflight")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 28, bold=True)
small_font = pygame.font.SysFont("Arial", 18)
big_font = pygame.font.SysFont("Arial", 64, bold=True)
medium_font = pygame.font.SysFont("Arial", 38, bold=True)


def make_cloud_sprite(kind: str, size: tuple[int, int]) -> pygame.Surface:
    """Generate an antialiased, transparent cloud sprite without image files."""
    scale = 3
    w, h = size
    surface = pygame.Surface((w * scale, h * scale), pygame.SRCALPHA)

    colors = {
        "normal": ((245, 251, 255), (204, 228, 244)),
        "moving": ((170, 226, 255), (95, 172, 224)),
        "storm": ((156, 159, 190), (97, 104, 145)),
        "charged": ((195, 159, 247), (120, 92, 189)),
        "background": ((246, 252, 255), (209, 231, 247)),
    }
    top, bottom = colors[kind]

    def ellipse(color, rect):
        pygame.draw.ellipse(
            surface, color,
            tuple(round(v * scale) for v in rect)
        )

    # Each cloud is drawn onto its own alpha-enabled surface, so the
    # empty pixels stay transparent. Its lower puffs are shaded.
    ellipse((*bottom, 195), (9, 40, w - 18, 34))
    ellipse((*bottom, 245), (18, 28, w - 36, 48))
    ellipse((*top, 255), (7, 33, w * 0.43, 38))
    ellipse((*top, 255), (w * 0.25, 13, w * 0.43, 58))
    ellipse((*top, 255), (w * 0.53, 30, w * 0.41, 40))
    ellipse((*top, 255), (18, 38, w - 36, 27))
    # Soft highlight across the top of the main puff.
    ellipse((255, 255, 255, 75), (w * 0.36, 19, w * 0.20, 9))

    return pygame.transform.smoothscale(surface, size)


CLOUD_SPRITES = {
    kind: make_cloud_sprite(kind, (185, 90))
    for kind in ("normal", "moving", "storm", "charged")
}
BACKGROUND_SPRITES = [
    make_cloud_sprite("background", size)
    for size in ((155, 70), (220, 100), (290, 130))
]

try:
    image = pygame.image.load(str(BASE_DIR / "player.png")).convert_alpha()
    PLAYER_IMAGE = pygame.transform.smoothscale(image, PLAYER_SIZE)
except (FileNotFoundError, pygame.error):
    PLAYER_IMAGE = pygame.Surface(PLAYER_SIZE, pygame.SRCALPHA)
    pygame.draw.circle(PLAYER_IMAGE, (255, 205, 140), (25, 13), 12)
    pygame.draw.rect(PLAYER_IMAGE, (237, 100, 95), (12, 24, 26, 23), border_radius=6)
    pygame.draw.rect(PLAYER_IMAGE, (52, 75, 110), (14, 44, 9, 6))
    pygame.draw.rect(PLAYER_IMAGE, (52, 75, 110), (28, 44, 9, 6))


# Local high scores: no server or login required. The JSON file is
# created next to this Python file after the first completed run.
def load_scores():
    try:
        data = json.loads(LEADERBOARD_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {}
        return {str(k)[:16]: int(v) for k, v in data.items()
                if isinstance(k, str) and isinstance(v, int) and v >= 0}
    except (FileNotFoundError, ValueError, OSError, TypeError):
        return {}


def save_score(username, score):
    scores = load_scores()
    scores[username] = max(score, scores.get(username, 0))
    try:
        temp = LEADERBOARD_FILE.with_suffix(".tmp")
        temp.write_text(json.dumps(scores, indent=2), encoding="utf-8")
        os.replace(temp, LEADERBOARD_FILE)
        return None
    except OSError as exc:
        return f"Cannot save scores: {exc}"


def reset_scores():
    """Clear the local leaderboard, replacing the score file atomically."""
    try:
        temp = LEADERBOARD_FILE.with_suffix(".tmp")
        temp.write_text("{}\n", encoding="utf-8")
        os.replace(temp, LEADERBOARD_FILE)
        return None
    except OSError as exc:
        return f"Could not reset leaderboard: {exc}"


def draw_center(text, y, face=font, color=WHITE):
    image = face.render(text, True, color)
    screen.blit(image, image.get_rect(center=(WIDTH // 2, y)))


def draw_leaderboard(scores, top=120):
    draw_center("LOCAL LEADERBOARD", top, medium_font)
    best = sorted(scores.items(), key=lambda pair: (-pair[1], pair[0].lower()))[:8]
    if not best:
        draw_center("No scores yet. Play a round!", top + 62, small_font)
    for rank, (username, score) in enumerate(best, 1):
        label = f"{rank:>2}. {username:<16}  {score:>6}"
        draw_center(label, top + 34 + rank * 34, font)
