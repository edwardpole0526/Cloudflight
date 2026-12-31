"""Players, clouds, collectibles and hazards used across game modes."""
from __future__ import annotations
from shared import *

class Booster:
    """A power-up mounted on a cloud, triggered when the player lands."""

    PROPERTIES = {
        "rocket": ("ROCKET", (244, 103, 64)),
        "magnet": ("MAGNET", (244, 111, 156)),
        "umbrella": ("UMBRELLA", (92, 164, 236)),
        "boat": ("BOAT", (78, 172, 207)),
        "rod": ("LIGHTNING ROD", (241, 193, 67)),
        "coat": ("JACKET", (89, 180, 235)),
        "shoes": ("SUCTION SHOES", (159, 119, 219)),
        "binoculars": ("BINOCULARS", (75, 175, 126)),
        "racket": ("TENNIS RACKET", (204, 102, 181)),
        "whistle": ("BIRD WHISTLE", (242, 163, 51)),
        "gun": ("BLASTER", (236, 85, 98)),
        "vest": ("BULLETPROOF VEST", (47, 189, 137)),
    }

    def __init__(self, cloud, kind):
        self.cloud = cloud
        self.kind = kind
        self.used = False
        self.phase = random.uniform(0, 6.28)
        self.hitbox = pygame.Rect(0, 0, 42, 42)

    def position(self, elapsed):
        # Sit directly on the collision surface of the cloud.
        # A subtle two-pixel bob adds life without detaching the power-up.
        x = self.cloud.rect.centerx
        y = self.cloud.rect.top - 19 + math.sin(elapsed * 2.8 + self.phase) * 2
        self.hitbox.center = (round(x), round(y))

    def draw(self, surface, camera_y, elapsed):
        if self.used or self.cloud.removed:
            return
        self.position(elapsed)
        cx, cy = self.hitbox.center
        cy -= round(camera_y)
        if cy < -65 or cy > HEIGHT + 65:
            return

        label, color = self.PROPERTIES[self.kind]
        # Translucent circular marker
        halo = pygame.Surface((58, 58), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*color, 68), (29, 29), 27)
        pygame.draw.circle(halo, (*color, 175), (29, 29), 23, 2)
        surface.blit(halo, (cx - 29, cy - 29))

        if self.kind == "gun":
            pygame.draw.rect(surface, (60, 74, 102), (cx - 17, cy - 9, 28, 11), border_radius=3)
            pygame.draw.rect(surface, (237, 103, 77), (cx + 5, cy - 7, 17, 6))
            pygame.draw.polygon(surface, (40, 53, 83), [(cx - 5, cy), (cx + 5, cy), (cx + 2, cy + 18), (cx - 4, cy + 18)])
        elif self.kind == "vest":
            pygame.draw.polygon(surface, (47, 180, 131), [(cx - 16, cy - 16), (cx - 6, cy - 22),
                                 (cx + 6, cy - 22), (cx + 16, cy - 16), (cx + 12, cy + 19), (cx - 12, cy + 19)])
            pygame.draw.rect(surface, WHITE, (cx - 4, cy - 12, 8, 23), border_radius=2)
        elif self.kind == "rocket":
            pygame.draw.polygon(surface, (248, 249, 255),
                                [(cx, cy - 17), (cx - 8, cy + 8), (cx + 8, cy + 8)])
            pygame.draw.polygon(surface, (230, 72, 70),
                                [(cx, cy - 17), (cx - 5, cy - 6), (cx + 5, cy - 6)])
            pygame.draw.circle(surface, (80, 184, 231), (cx, cy - 1), 4)
            pygame.draw.polygon(surface, (255, 186, 38),
                                [(cx - 5, cy + 8), (cx, cy + 20), (cx + 5, cy + 8)])
        elif self.kind == "magnet":
            pygame.draw.arc(surface, (251, 126, 164), (cx - 14, cy - 15, 28, 34),
                            math.pi, 2 * math.pi, 7)
            pygame.draw.rect(surface, (251, 126, 164), (cx - 14, cy - 2, 7, 16))
            pygame.draw.rect(surface, (251, 126, 164), (cx + 7, cy - 2, 7, 16))
            pygame.draw.rect(surface, WHITE, (cx - 14, cy + 8, 7, 6))
            pygame.draw.rect(surface, WHITE, (cx + 7, cy + 8, 7, 6))
        elif self.kind in COUNTER_ITEMS:
            # Compact, distinct icons. No extra image files are required.
            if self.kind == "umbrella":
                pygame.draw.arc(surface, color, (cx-20, cy-15, 40, 30), 0, math.pi, 7)
                pygame.draw.line(surface, color, (cx, cy), (cx, cy+20), 5)
                pygame.draw.arc(surface, color, (cx, cy+12, 14, 15), math.pi, 2*math.pi, 4)
            elif self.kind == "boat":
                pygame.draw.polygon(surface, color, [(cx-23, cy+4), (cx+23, cy+4), (cx+13, cy+18), (cx-14, cy+18)])
                pygame.draw.polygon(surface, WHITE, [(cx,cy-22),(cx,cy+1),(cx+17,cy+1)])
                pygame.draw.line(surface, (34,73,104), (cx,cy-22),(cx,cy+8),3)
            elif self.kind == "rod":
                pygame.draw.line(surface, color, (cx,cy-21), (cx,cy+20), 6)
                pygame.draw.polygon(surface, (255,241,130), [(cx+6,cy-17),(cx-10,cy+1),(cx,cy+1),(cx-7,cy+18),(cx+14,cy-6),(cx+3,cy-6)])
            elif self.kind == "coat":
                pygame.draw.polygon(surface, color, [(cx-10,cy-19),(cx+10,cy-19),(cx+22,cy+13),(cx+8,cy+18),(cx-8,cy+18),(cx-22,cy+13)])
                pygame.draw.line(surface, WHITE, (cx,cy-16),(cx,cy+15),2)
            elif self.kind == "shoes":
                for offset in (-10, 11):
                    pygame.draw.rect(surface, color, (cx+offset-12,cy+2,21,15),border_radius=4)
                    pygame.draw.rect(surface, WHITE, (cx+offset-12,cy+13,21,5),border_radius=2)
            elif self.kind == "binoculars":
                pygame.draw.circle(surface, color, (cx-11,cy+2), 12)
                pygame.draw.circle(surface, color, (cx+11,cy+2), 12)
                pygame.draw.circle(surface, (32,68,84), (cx-11,cy+2), 6)
                pygame.draw.circle(surface, (32,68,84), (cx+11,cy+2), 6)
            elif self.kind == "racket":
                pygame.draw.ellipse(surface, color, (cx-16, cy-24, 32, 36), 5)
                pygame.draw.line(surface, color, (cx, cy+11), (cx+9, cy+24), 6)
                for dx in (-6, 0, 6):
                    pygame.draw.line(surface, WHITE, (cx+dx, cy-18), (cx+dx, cy+7), 1)
            elif self.kind == "whistle":
                pygame.draw.rect(surface, color, (cx-17, cy-8, 29, 17), border_radius=6)
                pygame.draw.circle(surface, (255, 232, 170), (cx+8, cy-4), 5)
                pygame.draw.line(surface, color, (cx+12,cy), (cx+22,cy+12), 4)
        text = small_font.render(label, True, (25, 53, 80))
        surface.blit(text, text.get_rect(center=(cx, cy - 48)))


class Coin:
    """A collectible gold coin attached to a cloud until picked up."""

    def __init__(self, cloud):
        self.cloud = cloud
        self.collected = False
        self.phase = random.uniform(0, math.tau)

    def center(self, elapsed):
        return (self.cloud.rect.centerx,
                self.cloud.rect.top - 28 + round(3 * math.sin(elapsed * 4 + self.phase)))

    def draw(self, surface, camera_y, elapsed):
        if self.collected or self.cloud.removed:
            return
        cx, cy = self.center(elapsed)
        sy = round(cy - camera_y)
        if not -30 < sy < HEIGHT + 30:
            return
        pygame.draw.circle(surface, (182, 113, 24), (cx, sy + 2), 14)
        pygame.draw.circle(surface, (255, 206, 53), (cx, sy), 13)
        pygame.draw.circle(surface, (255, 238, 130), (cx, sy), 9, 2)
        pygame.draw.circle(surface, WHITE, (cx - 4, sy - 5), 3)


class Cloud:
    """A solid one-way platform; only blue clouds move horizontally."""

    def __init__(self, x: float, y: float, kind: str = "normal"):
        self.x = float(x)
        self.y = float(y)
        self.kind = kind
        self.rect = pygame.Rect(round(x), round(y), PLATFORM_WIDTH, PLATFORM_HEIGHT)
        self.phase = random.uniform(0, 2 * math.pi)
        self.time = 0.0
        self.direction = random.choice((-1, 1))
        self.speed = random.uniform(35, 58) if kind == "moving" else 0.0
        self.left_limit = max(16, self.x - 48)
        self.right_limit = min(WIDTH - PLATFORM_WIDTH - 16, self.x + 48)
        self.disappear_timer: float | None = None
        self.removed = False
        self.respawn_timer = 0.0
        self.dx = 0.0
        # A charged cloud attacks the platform immediately below it once.
        self.target_cloud = None
        self.charge_state = "ready"  # ready, warning, striking, done
        self.charge_timer = 0.0
        self.charge_hit = False

    def update(self, dt: float) -> None:
        self.time += dt
        previous_x = self.x
        if self.kind == "moving":
            self.x += self.direction * self.speed * dt
            if self.x <= self.left_limit:
                self.x = self.left_limit
                self.direction = 1
            elif self.x >= self.right_limit:
                self.x = self.right_limit
                self.direction = -1
            self.rect.x = round(self.x)
        self.dx = self.x - previous_x
        # Storm clouds temporarily vanish, then come back in place.
        if self.kind == "storm":
            if self.removed:
                self.respawn_timer -= dt
                if self.respawn_timer <= 0:
                    self.removed = False
                    self.respawn_timer = 0.0
                    self.disappear_timer = None
            elif self.disappear_timer is not None:
                self.disappear_timer -= dt
                if self.disappear_timer <= 0:
                    self.removed = True
                    self.disappear_timer = None
                    self.respawn_timer = STORM_RESPAWN_DELAY

    def land(self) -> None:
        if self.kind == "storm" and not self.removed and self.disappear_timer is None:
            self.disappear_timer = STORM_DISAPPEAR_DELAY

    def draw(self, surface: pygame.Surface, camera_y: float) -> None:
        if self.removed:
            return
        # Collision is always at rect.top. Only a small visual bob is animated.
        bob = 3.2 * math.sin(self.time * 1.6 + self.phase)
        draw_y = round(self.y - camera_y - 35 + bob)
        if draw_y < -110 or draw_y > HEIGHT + 80:
            return
        sprite = CLOUD_SPRITES[self.kind]
        if self.kind == "storm" and self.disappear_timer is not None:
            if self.disappear_timer < 0.45 and int(self.time * 17) % 2 == 0:
                sprite = sprite.copy()
                sprite.set_alpha(110)
        surface.blit(sprite, (round(self.x - 15), draw_y))


class Player:
    def __init__(self):
        self.x = 400.0 - PLAYER_SIZE[0] / 2
        self.y = 520.0 - PLAYER_SIZE[1]
        self.vy = 0.0
        self.grounded_on: Cloud | None = None
        self.boost_text = ""
        self.boost_message_time = 0.0
        self.rocket_effect_time = 0.0
        self.knockback_vx = 0.0
        self.knockback_time = 0.0
        self.rect = pygame.Rect(round(self.x), round(self.y), *PLAYER_SIZE)

    def update(self, dt: float, platforms: list[Cloud], jump: bool, speed_multiplier: float = 1.0,
               wind_speed: float = 0.0, left_keys=None, right_keys=None) -> None:
        keys = pygame.key.get_pressed()
        left_keys = left_keys or (pygame.K_LEFT, pygame.K_a)
        right_keys = right_keys or (pygame.K_RIGHT, pygame.K_d)
        move = int(any(keys[k] for k in right_keys)) - int(any(keys[k] for k in left_keys))
        # Ride horizontal clouds with the player.
        if self.grounded_on is not None and not self.grounded_on.removed:
            self.x += self.grounded_on.dx
        # Birds force a short, uncontrollable sideways slide, even on clouds.
        if self.knockback_time > 0:
            self.x += self.knockback_vx * dt
            self.knockback_time = max(0.0, self.knockback_time - dt)
        else:
            self.x += MOVE_SPEED * speed_multiplier * move * dt
        # A breeze from the right applies a gentle leftward drift even in midair.
        self.x += wind_speed * dt
        self.x = max(0, min(WIDTH - PLAYER_SIZE[0], self.x))

        # Only remain supported by a VISIBLE platform beneath our feet.
        # A boost or side step must never leave an invisible support behind.
        if self.grounded_on is not None:
            platform = self.grounded_on
            overlaps = (self.x + PLAYER_SIZE[0] > platform.rect.left + 10
                        and self.x < platform.rect.right - 10)
            if platform.removed or not overlaps:
                self.grounded_on = None

        if jump and self.grounded_on is not None:
            self.vy = JUMP_SPEED
            self.grounded_on = None

        if self.grounded_on is not None:
            self.y = self.grounded_on.rect.top - PLAYER_SIZE[1]
            self.vy = 0.0
        else:
            old_bottom = self.y + PLAYER_SIZE[1]
            self.vy += GRAVITY * dt
            self.y += self.vy * dt
            if self.vy >= 0 and self.knockback_time <= 0:
                for cloud in platforms:
                    if cloud.removed:
                        continue
                    r = cloud.rect
                    if (
                        old_bottom <= r.top + 2
                        and self.y + PLAYER_SIZE[1] >= r.top
                        and self.x + PLAYER_SIZE[0] > r.left + 12
                        and self.x < r.right - 12
                    ):
                        self.y = r.top - PLAYER_SIZE[1]
                        self.vy = 0.0
                        self.grounded_on = cloud
                        cloud.land()
                        break

        self.boost_message_time = max(0.0, self.boost_message_time - dt)
        self.rocket_effect_time = max(0.0, self.rocket_effect_time - dt)
        self.rect.topleft = (round(self.x), round(self.y))

    def hit_by_bird(self, direction):
        # Disconnect from platforms so the player cannot "float" on them.
        self.grounded_on = None
        self.knockback_vx = direction * BIRD_KNOCKBACK_SPEED
        self.knockback_time = BIRD_KNOCKBACK_DURATION
        self.vy = max(self.vy, 320.0)
        self.y += 8.0
        self.rect.topleft = (round(self.x), round(self.y))
        self.boost_text = "BIRD KNOCKBACK!"
        self.boost_message_time = 1.1

    def boost(self, kind):
        if kind == "rocket":
            self.grounded_on = None
            self.vy = ROCKET_LAUNCH_SPEED
            self.rocket_effect_time = 1.0
            self.boost_text = "ROCKET LAUNCH!"
            self.boost_message_time = 1.4

    def draw(self, surface: pygame.Surface, camera_y: float) -> None:
        surface.blit(PLAYER_IMAGE, (round(self.x), round(self.y - camera_y)))
        sx, sy = round(self.x), round(self.y - camera_y)
        if self.rocket_effect_time > 0:
            # Visible exhaust underneath the character during launch.
            flame_length = 16 + int(18 * self.rocket_effect_time)
            pygame.draw.polygon(surface, (255, 119, 37), [
                (sx + 15, sy + 46), (sx + 25, sy + 46 + flame_length),
                (sx + 35, sy + 46)
            ])
            pygame.draw.polygon(surface, (255, 232, 111), [
                (sx + 20, sy + 46), (sx + 25, sy + 40 + flame_length),
                (sx + 30, sy + 46)
            ])



class BirdObstacle:
    """Screen-crossing bird that knocks the player sideways and off clouds."""

    def __init__(self, y):
        self.direction = random.choice((-1, 1))
        self.x = -70.0 if self.direction == 1 else WIDTH + 70.0
        self.y = float(y)
        self.speed = random.uniform(BIRD_SPEED_MIN, BIRD_SPEED_MAX)
        self.phase = random.random() * math.tau
        self.rect = pygame.Rect(round(self.x), round(self.y), 54, 36)
        self.hit = False

    def update(self, dt, elapsed):
        self.x += self.direction * self.speed * dt
        self.rect.topleft = (round(self.x), round(self.y + 5 * math.sin(elapsed * 6 + self.phase)))

    def gone(self):
        return (self.x > WIDTH + 100 if self.direction == 1 else self.x < -130)

    def draw(self, surface, camera_y, elapsed):
        cx = self.rect.centerx
        cy = round(self.rect.centery - camera_y)
        if cy < -75 or cy > HEIGHT + 75:
            return
        flap = int(9 * math.sin(elapsed * 15 + self.phase))
        pygame.draw.ellipse(surface, (68, 73, 109), (cx - 19, cy - 10, 39, 24))
        pygame.draw.polygon(surface, (94, 105, 143),
                            [(cx - 6, cy), (cx - 35, cy - 11 + flap), (cx - 18, cy + 10)])
        pygame.draw.polygon(surface, (94, 105, 143),
                            [(cx + 6, cy), (cx + 35, cy - 11 + flap), (cx + 18, cy + 10)])
        beak_x = cx + 24 * self.direction
        pygame.draw.polygon(surface, (255, 193, 55),
                            [(beak_x, cy - 4), (beak_x + 13 * self.direction, cy),
                             (beak_x, cy + 4)])
        pygame.draw.circle(surface, WHITE, (cx + 11 * self.direction, cy - 4), 4)
        pygame.draw.circle(surface, (22, 38, 59), (cx + 12 * self.direction, cy - 4), 2)


class PlaneObstacle:
    """A flying plane. Contact deducts points once per plane."""

    def __init__(self, y):
        self.direction = random.choice((-1, 1))
        self.x = -145.0 if self.direction == 1 else WIDTH + 145.0
        self.y = float(y)
        self.speed = random.uniform(205, 285)
        self.rect = pygame.Rect(round(self.x), round(self.y), 110, 42)
        self.hit = False

    def update(self, dt):
        self.x += self.direction * self.speed * dt
        self.rect.topleft = (round(self.x), round(self.y))

    def gone(self):
        return self.x > WIDTH + 160 if self.direction == 1 else self.x < -180

    def draw(self, surface, camera_y):
        x = self.rect.centerx
        y = round(self.rect.centery - camera_y)
        if not -70 < y < HEIGHT + 70:
            return
        body = (245, 94, 75) if not self.hit else (182, 120, 115)
        # Visually distinct plane with a wide wing and nose.
        pygame.draw.ellipse(surface, body, (x - 53, y - 13, 106, 26))
        pygame.draw.polygon(surface, (225, 230, 242),
                            [(x - 12, y - 7), (x + 5, y - 32),
                             (x + 39, y - 32), (x + 22, y - 5)])
        pygame.draw.polygon(surface, (208, 215, 233),
                            [(x - 16, y + 5), (x + 9, y + 28),
                             (x + 40, y + 28), (x + 18, y + 5)])
        tail = x - 42 * self.direction
        pygame.draw.polygon(surface, (70, 96, 147),
                            [(tail - 9, y), (tail - 9, y - 23), (tail + 9, y)])
        nose = x + 49 * self.direction
        pygame.draw.circle(surface, (255, 219, 89), (nose, y - 1), 6)


class ShootingStar:
    """Fast diagonal hazard: one touch immediately ends the run."""

    def __init__(self, camera_y):
        self.direction = random.choice((-1, 1))
        # Start beyond an upper corner of the visible camera area.
        self.x = -85.0 if self.direction == 1 else WIDTH + 85.0
        self.y = camera_y + random.randint(35, 165)
        self.vx = self.direction * random.uniform(380, 475)
        self.vy = random.uniform(95, 145)
        self.rect = pygame.Rect(round(self.x), round(self.y), 36, 36)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rect.center = (round(self.x), round(self.y))

    def gone(self, camera_y):
        return (self.x > WIDTH + 110 or self.x < -110
                or self.y - camera_y > HEIGHT + 110)

    def draw(self, surface, camera_y):
        cx = round(self.x)
        cy = round(self.y - camera_y)
        if not -60 < cy < HEIGHT + 60:
            return
        # Glowing trail runs opposite the travel direction.
        tail = pygame.Surface((170, 70), pygame.SRCALPHA)
        start = 85
        pygame.draw.line(tail, (255, 231, 124, 95),
                         (start, 35), (start - 76 * self.direction, 8), 15)
        pygame.draw.line(tail, (255, 251, 206, 185),
                         (start, 35), (start - 55 * self.direction, 15), 6)
        surface.blit(tail, (cx - start, cy - 35))
        points = []
        for i in range(10):
            angle = -math.pi / 2 + math.pi * i / 5
            radius = 20 if i % 2 == 0 else 9
            points.append((round(cx + math.cos(angle) * radius),
                           round(cy + math.sin(angle) * radius)))
        pygame.draw.polygon(surface, (255, 226, 75), points)
        pygame.draw.polygon(surface, WHITE, points, 2)


class Meteor:
    """Falling meteor with a fiery trail. Contact ends the run."""

    def __init__(self, camera_y):
        self.radius = random.randint(12, 20)
        self.x = float(random.randint(35, WIDTH - 35))
        self.y = float(camera_y - self.radius - 35)
        self.vx = random.uniform(-85.0, 85.0)
        self.vy = random.uniform(390.0, 610.0)
        self.phase = random.uniform(0, math.tau)
        self.rect = pygame.Rect(0, 0, self.radius * 2 - 8, self.radius * 2 - 8)
        self.update_hitbox()

    def update_hitbox(self):
        self.rect.center = (round(self.x), round(self.y))

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.update_hitbox()

    def gone(self, camera_y):
        return self.y - camera_y > HEIGHT + 80 or self.x < -100 or self.x > WIDTH + 100

    def draw(self, surface, camera_y, elapsed):
        cx, cy = round(self.x), round(self.y - camera_y)
        if cy < -100 or cy > HEIGHT + 85:
            return
        # Tail points opposite the falling direction. The body is the hitbox.
        tail_length = self.radius * 4
        trail = pygame.Surface((self.radius * 7, tail_length + self.radius * 3), pygame.SRCALPHA)
        tx = trail.get_width() // 2
        ty = tail_length + self.radius
        pygame.draw.polygon(trail, (255, 95, 35, 85), [
            (tx - self.radius, ty), (tx + self.radius, ty),
            (tx - int(self.vx * .10), ty - tail_length)
        ])
        pygame.draw.polygon(trail, (255, 205, 80, 145), [
            (tx - self.radius // 2, ty), (tx + self.radius // 2, ty),
            (tx - int(self.vx * .07), ty - tail_length * 3 // 4)
        ])
        surface.blit(trail, (cx - tx, cy - ty))
        pygame.draw.circle(surface, (255, 120, 45), (cx, cy), self.radius + 4)
        pygame.draw.circle(surface, (106, 69, 70), (cx, cy), self.radius)
        pygame.draw.circle(surface, (171, 105, 73),
                           (cx - self.radius // 4, cy - self.radius // 4), self.radius // 3)
        pygame.draw.circle(surface, (248, 183, 100),
                           (cx + self.radius // 3, cy + self.radius // 5), max(3, self.radius // 5))
