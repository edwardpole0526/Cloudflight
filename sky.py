"""Scrolling clouds, atmospheric gradient and background rendering."""
from __future__ import annotations
from shared import *

class Sky:
    """Altitude-based sky gradient with two independently scrolling cloud layers."""

    def __init__(self):
        rng = random.Random(4242)
        self.layers = []
        for depth, count in [(0.11, 16), (0.24, 12)]:
            clouds = []
            for _ in range(count):
                clouds.append((rng.randrange(-70, WIDTH), rng.randrange(0, 1700),
                               rng.randrange(3), rng.uniform(0, 6.28)))
            self.layers.append((depth, clouds))
        self.cached_altitude = -1
        self.cached_surface = None

    @staticmethod
    def mix(a, b, t):
        t = max(0.0, min(1.0, t))
        return tuple(round(x + (y - x) * t) for x, y in zip(a, b))

    def draw(self, surface: pygame.Surface, camera_y: float, score: int, elapsed: float) -> None:
        # Rebuild sky only when altitude enters a new band.
        band = max(0, score // 100)
        if band != self.cached_altitude:
            altitude = min(1.0, band * 100 / 6500)
            upper = self.mix((75, 164, 224), (30, 40, 113), altitude)
            lower = self.mix((176, 227, 252), (105, 121, 202), altitude)
            sky = pygame.Surface((WIDTH, HEIGHT))
            for y in range(HEIGHT):
                pygame.draw.line(sky, self.mix(upper, lower, y / HEIGHT),
                                 (0, y), (WIDTH, y))
            self.cached_surface = sky
            self.cached_altitude = band
        surface.blit(self.cached_surface, (0, 0))

        # Fixed background-cloud patterns loop vertically without popping.
        for depth, clouds in self.layers:
            for x, base_y, sprite_index, phase in clouds:
                sprite = BACKGROUND_SPRITES[sprite_index]
                y = ((base_y - camera_y * depth) % 1700) - 350
                x_draw = x + math.sin(elapsed * 0.24 + phase) * (8 + depth * 16)
                if -160 < y < HEIGHT + 120:
                    translucent = sprite.copy()
                    translucent.set_alpha(90 if depth < 0.2 else 140)
                    surface.blit(translucent, (round(x_draw), round(y)))
