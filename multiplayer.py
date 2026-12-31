"""Two-player competitive mode, combat, pickups and weather."""
from __future__ import annotations
from shared import *
from entities import *
from sky import Sky

class MultiplayerBullet:
    """Small colorful arcade projectile, limited range."""

    def __init__(self, owner, player, direction):
        self.owner = owner
        self.direction = direction
        self.x = float(player.rect.centerx + direction * 24)
        self.y = float(player.rect.centery - 4)
        self.life = MULTI_BULLET_LIFETIME
        self.rect = pygame.Rect(0, 0, 16, 7)
        self.rect.center = (round(self.x), round(self.y))

    def update(self, dt):
        self.x += self.direction * MULTI_BULLET_SPEED * dt
        self.life -= dt
        self.rect.center = (round(self.x), round(self.y))

    def draw(self, surface, camera_y):
        sx, sy = round(self.x), round(self.y - camera_y)
        pygame.draw.line(surface, (255, 174, 67), (sx - self.direction * 24, sy),
                         (sx, sy), 5)
        pygame.draw.ellipse(surface, (255, 244, 156), (sx - 8, sy - 5, 16, 10))


class MultiplayerGame:
    """Local two-player cloud race with punching, rare blasters and vest pickups.

    Singleplayer Game, its shop, items, and leaderboard are unchanged.
    Multiplayer uses normal/moving clouds and platform-mounted power-ups.
    Counter items protect one disaster; rockets give a short climbing burst.
    """

    WEATHER_TYPES = ('rain', 'snow', 'meteor', 'lightning', 'fog', 'wind')

    def __init__(self, p1_name='Player 1', p2_name='Player 2'):
        self.names = (p1_name, p2_name)
        self.sky = Sky()
        self.push_enabled = True
        self.reset()

    def reset(self):
        self.players = [Player(), Player()]
        self.players[0].x = 315.0
        self.players[1].x = 390.0
        self.start_cloud = Cloud(270, 520, 'normal')
        self.clouds = [self.start_cloud]
        self.highest = self.start_cloud
        for player in self.players:
            player.y = 520 - PLAYER_SIZE[1]
            player.grounded_on = self.start_cloud
            player.rect.topleft = (round(player.x), round(player.y))
        self.camera_y = 0.0
        self.elapsed = 0.0
        self.over = False
        self.winner = None
        self.message = ''
        self.heights = [0, 0]
        self.push_cooldowns = [0.0, 0.0]
        self.punch_animations = [0.0, 0.0]
        self.punch_directions = [1, -1]
        self.facing = [1, -1]
        self.guns = [0, 0]  # Number of shots remaining for each player
        self.vests = [False, False]  # Each vest blocks exactly one bullet
        self.bullets = []
        self.hit_sparks = []
        self.boosters = []
        self.powerups_by_cloud = {}
        self.gear = [set(), set()]
        self.weather_protection = [False, False]
        self.pickup_messages = ['', '']
        self.pickup_message_timers = [0.0, 0.0]
        self.weather_kind = None
        self.weather_elapsed = 0.0
        self.weather_timer = random.uniform(14, 20)
        self.last_weather = None
        self.flood_height = 0.0
        self.meteors = []
        self.meteor_warning = 0.0
        self.meteor_spawn_timer = 0.0
        self.lightning_warning = 0.0
        self.lightning_strike = 0.0
        self.lightning_x = WIDTH // 2
        self.rain_drops = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                            random.uniform(450, 740)) for _ in range(95)]
        self.snow_flakes = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                             random.uniform(35, 95)) for _ in range(90)]
        self.generate_clouds()

    def generate_clouds(self):
        # Each tier has one reliable main platform plus 1-2 side routes.
        # Nearby tier gaps stay within the ordinary jump height.
        while self.highest.y > self.camera_y - 350:
            previous = self.highest
            y = previous.y - random.randint(78, 98)
            x = max(18, min(WIDTH - PLATFORM_WIDTH - 18,
                            previous.x + random.randint(-95, 95)))
            kind = random.choices(('normal', 'moving'), weights=(78, 22))[0]
            main_cloud = Cloud(x, y, kind)
            self.clouds.append(main_cloud)
            self.add_cloud_pickup(main_cloud)
            self.highest = main_cloud
            # Extra platforms let opponents choose different routes.
            other_xs = [max(18, x - random.randint(155, 235)),
                        min(WIDTH - PLATFORM_WIDTH - 18, x + random.randint(155, 235))]
            random.shuffle(other_xs)
            for extra_x in other_xs[:random.choice((1, 2))]:
                if all(abs(extra_x - c.x) >= 110 or abs(y - c.y) > 35
                       for c in self.clouds):
                    side_kind = random.choices(('normal', 'moving'), weights=(85, 15))[0]
                    side_cloud = Cloud(extra_x, y + random.randint(-13, 13), side_kind)
                    self.clouds.append(side_cloud)
                    self.add_cloud_pickup(side_cloud)
        # Storm/charged clouds remain disabled in multiplayer, but power-ups return.

    def add_cloud_pickup(self, cloud):
        # The blaster and vest are multiplayer-only and much rarer than boosters.
        roll = random.random()
        if roll < MULTI_VEST_DROP_CHANCE:
            kind = 'vest'
        elif roll < MULTI_VEST_DROP_CHANCE + MULTI_GUN_DROP_CHANCE:
            kind = 'gun'
        elif roll < MULTI_VEST_DROP_CHANCE + MULTI_GUN_DROP_CHANCE + 0.13:
            kind = random.choices(
                ['rocket', 'umbrella', 'boat', 'rod', 'coat', 'shoes', 'binoculars'],
                weights=[52, 8, 8, 8, 8, 8, 8],
            )[0]
        else:
            return
        item = Booster(cloud, kind)
        self.boosters.append(item)
        self.powerups_by_cloud[cloud] = item

    def pickup(self, index, cloud):
        item = self.powerups_by_cloud.get(cloud)
        if item is None or item.used:
            return
        item.used = True
        kind = item.kind
        player = self.players[index]
        if kind == 'gun':
            self.guns[index] += MULTI_GUN_AMMO
            message = f'BLASTER: +{MULTI_GUN_AMMO} SHOTS!'
        elif kind == 'vest':
            self.vests[index] = True
            message = 'BULLETPROOF VEST READY!'
        elif kind == 'rocket':
            # Less extreme than Endless rockets so the rival has time to react.
            player.grounded_on = None
            player.vy = -970.0
            player.rocket_effect_time = 0.9
            message = 'ROCKET BOOST!'
        else:
            self.gear[index].add(kind)
            message = 'PICKED UP ' + COUNTER_ITEMS[kind][0].upper()
            # If the right disaster is already underway, protect this occurrence.
            if self.weather_kind == COUNTER_ITEMS[kind][1]:
                self.activate_weather_gear(index)
        self.pickup_messages[index] = message
        self.pickup_message_timers[index] = 2.0

    def activate_weather_gear(self, index):
        matching = {
            'rain': 'boat', 'snow': 'coat', 'meteor': 'umbrella',
            'lightning': 'rod', 'wind': 'shoes', 'fog': 'binoculars',
        }
        key = matching.get(self.weather_kind)
        if key in self.gear[index]:
            self.gear[index].remove(key)
            self.weather_protection[index] = True
            self.pickup_messages[index] = COUNTER_ITEMS[key][0].upper() + ' ACTIVE!'
            self.pickup_message_timers[index] = 2.0


    def fire(self, index):
        """Shoot toward your opponent; a vest blocks one bullet, otherwise it is a KO."""
        if self.over or self.guns[index] <= 0:
            return False
        shooter = self.players[index]
        self.guns[index] -= 1
        self.bullets.append(MultiplayerBullet(index, shooter, self.facing[index]))
        self.pickup_messages[index] = f'PEW! {self.guns[index]} SHOTS LEFT'
        self.pickup_message_timers[index] = 0.7
        return True

    def update_bullets(self, dt):
        for bullet in self.bullets:
            bullet.update(dt)
            target_index = 1 - bullet.owner
            defender = self.players[target_index]
            if bullet.life > 0 and bullet.rect.colliderect(defender.rect):
                bullet.life = 0
                self.hit_sparks.append([bullet.x, bullet.y, 0.45, target_index])
                if self.vests[target_index]:
                    self.vests[target_index] = False
                    self.pickup_messages[target_index] = 'VEST BLOCKED THE SHOT!'
                    self.pickup_message_timers[target_index] = 1.8
                else:
                    self.eliminate([target_index], 'BLASTER HIT')
                    break
        self.bullets = [b for b in self.bullets if b.life > 0 and -30 < b.x < WIDTH + 30]
        for spark in self.hit_sparks:
            spark[2] -= dt
        self.hit_sparks = [sp for sp in self.hit_sparks if sp[2] > 0]

    def shove(self, attacker_index):
        """Always show a punch on key press; only a nearby shared-cloud foe is hit.

        A successful hit gives a recoverable sideways shove and small hop.
        Misses still trigger the animation and the same punch cooldown.
        """
        if self.over or self.push_cooldowns[attacker_index] > 0:
            return False
        attacker = self.players[attacker_index]
        defender = self.players[1 - attacker_index]
        # Punch toward current facing when the enemy is out of reach.
        direction = self.facing[attacker_index]
        shared = (attacker.grounded_on is not None
                  and attacker.grounded_on is defender.grounded_on)
        close = abs(attacker.rect.centerx - defender.rect.centerx) <= 86
        if shared and close:
            direction = 1 if defender.rect.centerx >= attacker.rect.centerx else -1
            if attacker.rect.centerx == defender.rect.centerx:
                direction = self.facing[attacker_index]

        self.punch_animations[attacker_index] = 0.34
        self.punch_directions[attacker_index] = direction
        self.push_cooldowns[attacker_index] = 1.45

        if not self.push_enabled or not (shared and close):
            return False
        defender.grounded_on = None
        defender.vy = -390.0
        defender.knockback_vx = direction * 260.0
        defender.knockback_time = 0.26
        defender.x = max(0, min(WIDTH - PLAYER_SIZE[0], defender.x + direction * 6))
        defender.y -= 3.0
        defender.rect.topleft = (round(defender.x), round(defender.y))
        self.hit_sparks.append([defender.rect.centerx, defender.rect.centery, 0.34, 1 - attacker_index])
        return True

    def eliminate(self, indices, reason):
        if self.over or not indices:
            return
        self.over = True
        if len(indices) >= 2:
            self.winner = None
            self.message = f'DRAW! {reason}'
        else:
            self.winner = 1 - indices[0]
            self.message = f'{self.names[self.winner]} WINS! {reason}'

    def update_weather(self, dt):
        # Exactly one natural disaster is active at once in multiplayer.
        if self.weather_kind is None:
            self.weather_timer -= dt
            if self.weather_timer <= 0:
                options = [w for w in self.WEATHER_TYPES if w != self.last_weather]
                self.weather_kind = random.choice(options)
                self.weather_protection = [False, False]
                for idx in (0, 1):
                    self.activate_weather_gear(idx)
                self.last_weather = self.weather_kind
                self.weather_elapsed = 0.0
                if self.weather_kind == 'meteor':
                    self.meteor_warning = METEOR_WARNING_DURATION
                    self.meteor_spawn_timer = 0.12
                    self.meteors.clear()
                elif self.weather_kind == 'lightning':
                    self.lightning_warning = LIGHTNING_WARNING_DURATION
                    self.lightning_strike = 0.0
                    # A single marked lane can be dodged by both players.
                    target = random.choice(self.players)
                    self.lightning_x = max(42, min(WIDTH - 42, target.rect.centerx))
            return
        self.weather_elapsed += dt
        kind = self.weather_kind
        duration = {'rain': RAIN_DURATION, 'snow': SNOW_DURATION,
                    'meteor': METEOR_WARNING_DURATION + METEOR_SHOWER_DURATION,
                    'lightning': LIGHTNING_WARNING_DURATION + LIGHTNING_STRIKE_DURATION,
                    'fog': FOG_DURATION, 'wind': WIND_DURATION}[kind]
        if kind == 'rain':
            self.flood_height = RAIN_MAX_FLOOD_HEIGHT * min(1.0, self.weather_elapsed / RAIN_DURATION)
            self.rain_drops = [((x - speed * .23 * dt) % WIDTH,
                                (y + speed * dt) % HEIGHT, speed)
                               for x, y, speed in self.rain_drops]
        elif kind == 'snow':
            self.snow_flakes = [((x + 12 * dt) % WIDTH, (y + speed * dt) % HEIGHT, speed)
                                for x, y, speed in self.snow_flakes]
        elif kind == 'meteor':
            if self.meteor_warning > 0:
                self.meteor_warning = max(0.0, self.meteor_warning - dt)
            else:
                self.meteor_spawn_timer -= dt
                if self.meteor_spawn_timer <= 0:
                    self.meteors.append(Meteor(self.camera_y))
                    self.meteor_spawn_timer = random.uniform(*METEOR_SPAWN_INTERVAL)
        elif kind == 'lightning':
            if self.lightning_warning > 0:
                self.lightning_warning = max(0.0, self.lightning_warning - dt)
                if self.lightning_warning == 0:
                    self.lightning_strike = LIGHTNING_STRIKE_DURATION
            elif self.lightning_strike > 0:
                self.lightning_strike = max(0.0, self.lightning_strike - dt)
        if self.weather_elapsed >= duration:
            self.weather_kind = None
            self.weather_elapsed = 0.0
            self.weather_timer = random.uniform(*WEATHER_BREAK_INTERVAL)
            self.flood_height = 0.0
            self.meteor_warning = 0.0
            self.meteors.clear()
            self.lightning_warning = 0.0
            self.lightning_strike = 0.0
            self.weather_protection = [False, False]

    def update(self, dt, jumps):
        if self.over:
            return
        self.elapsed += dt
        self.update_weather(dt)
        for i in range(2):
            self.punch_animations[i] = max(0.0, self.punch_animations[i] - dt)
        for cloud in self.clouds:
            cloud.update(dt)
        for i, player in enumerate(self.players):
            if i == 0:
                left, right = (pygame.K_a,), (pygame.K_d,)
            else:
                left, right = (pygame.K_LEFT,), (pygame.K_RIGHT,)
            previous_ground = player.grounded_on
            keys = pygame.key.get_pressed()
            if keys[right[0]] and not keys[left[0]]:
                self.facing[i] = 1
            elif keys[left[0]] and not keys[right[0]]:
                self.facing[i] = -1
            protected = self.weather_protection[i]
            player.update(dt, self.clouds, jumps[i], left_keys=left, right_keys=right,
                          speed_multiplier=(SNOW_MOVE_MULTIPLIER if self.weather_kind == 'snow' and not protected else 1.0),
                          wind_speed=(-WIND_PUSH_SPEED if self.weather_kind == 'wind' and not protected else 0.0))
            if player.grounded_on is not None and player.grounded_on is not previous_ground:
                self.pickup(i, player.grounded_on)
            self.push_cooldowns[i] = max(0.0, self.push_cooldowns[i] - dt)
            self.pickup_message_timers[i] = max(0.0, self.pickup_message_timers[i] - dt)
            self.heights[i] = max(self.heights[i], max(0, 520 - player.rect.bottom))
        leader_y = min(player.y for player in self.players)
        target = leader_y - HEIGHT * 0.31
        if target < self.camera_y:
            self.camera_y += (target - self.camera_y) * (1 - math.exp(-12 * dt))
        self.update_bullets(dt)
        if self.over:
            return
        self.generate_clouds()
        self.clouds = [c for c in self.clouds if c.y < self.camera_y + HEIGHT + 170]
        self.boosters = [b for b in self.boosters if not b.used and b.cloud in self.clouds]
        self.powerups_by_cloud = {b.cloud: b for b in self.boosters}
        for player in self.players:
            if player.grounded_on not in self.clouds:
                player.grounded_on = None
        eliminated = [i for i, p in enumerate(self.players)
                      if p.y - self.camera_y > HEIGHT + 8]
        if eliminated:
            self.eliminate(eliminated, 'OUT OF VIEW')
            return
        if self.weather_kind == 'rain':
            water_top = HEIGHT - self.flood_height
            flooded = [i for i, p in enumerate(self.players)
                       if not self.weather_protection[i] and p.rect.bottom - self.camera_y >= water_top]
            if flooded:
                self.eliminate(flooded, 'FLOOD')
                return
        if self.weather_kind == 'meteor':
            for meteor in self.meteors:
                meteor.update(dt)
            hit = [i for i, player in enumerate(self.players)
                   if not self.weather_protection[i] and any(player.rect.colliderect(m.rect) for m in self.meteors)]
            self.meteors = [m for m in self.meteors if not m.gone(self.camera_y)]
            if hit:
                self.eliminate(hit, 'METEOR HIT')
                return
        if self.weather_kind == 'lightning' and self.lightning_strike > 0:
            lane = pygame.Rect(round(self.lightning_x - LIGHTNING_STRIKE_WIDTH / 2),
                               round(self.camera_y - 100), LIGHTNING_STRIKE_WIDTH, HEIGHT + 200)
            hit = [i for i, player in enumerate(self.players)
                   if not self.weather_protection[i] and player.rect.colliderect(lane)]
            if hit:
                self.eliminate(hit, 'LIGHTNING STRIKE')

    def draw_weather(self):
        """Use the same disaster visual language as singleplayer Endless mode."""
        kind = self.weather_kind
        if kind == 'rain':
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((30, 65, 115, 40))
            screen.blit(veil, (0, 0))
            for x, y, _ in self.rain_drops:
                px, py = int(x), int(y)
                pygame.draw.line(screen, (184, 220, 255), (px, py),
                                 (px - 7, py + 17), 2)
            water_top = HEIGHT - round(self.flood_height)
            if water_top < HEIGHT:
                water = pygame.Surface((WIDTH, HEIGHT - water_top), pygame.SRCALPHA)
                water.fill((29, 114, 209, 200))
                screen.blit(water, (0, water_top))
                points = [(x, water_top + round(5 * math.sin(x * .045 + self.elapsed * 5)))
                          for x in range(0, WIDTH + 1, 8)]
                pygame.draw.lines(screen, (198, 237, 255), False, points, 3)
            draw_center(f'FLOOD! WATER RISING  {max(0, RAIN_DURATION - self.weather_elapsed):.0f}s',
                        148, font, (248, 252, 255))

        elif kind == 'snow':
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((202, 226, 251, 70))
            screen.blit(veil, (0, 0))
            # Same frost line across clouds as in Endless.
            for cloud in self.clouds:
                if cloud.removed:
                    continue
                cy = round(cloud.y - self.camera_y)
                if -20 < cy < HEIGHT + 20:
                    pygame.draw.line(screen, (220, 247, 255),
                                     (cloud.rect.left + 6, cy - 2),
                                     (cloud.rect.right - 6, cy - 2), 4)
            for x, y, _ in self.snow_flakes:
                pygame.draw.circle(screen, WHITE, (int(x), int(y)), 2)
            draw_center(f'SNOW: PLAYER SLOWED  {max(0, SNOW_DURATION - self.weather_elapsed):.0f}s',
                        148, font, (27, 78, 125))

        elif kind == 'wind':
            for j in range(22):
                y = 75 + (j * 41) % (HEIGHT - 105)
                x = round((j * 101 - self.elapsed * 150) % (WIDTH + 110))
                pygame.draw.line(screen, (198, 225, 245), (x, y),
                                 (x - 40 - (j % 3) * 10, y), 2)
            draw_center(f'WIND FROM RIGHT  {max(0, WIND_DURATION - self.weather_elapsed):.1f}s',
                        148, small_font, (26, 57, 97))

        elif kind == 'fog':
            # Match Endless's dense fog while preserving clear binocular circles.
            fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fog.fill((230, 236, 243, FOG_OPACITY))
            for i, player in enumerate(self.players):
                if self.weather_protection[i]:
                    center = (round(player.rect.centerx),
                              round(player.rect.centery - self.camera_y))
                    pygame.draw.circle(fog, (0, 0, 0, 0), center, 145)
                    pygame.draw.circle(fog, (65, 96, 110, 160), center, 145, 4)
            screen.blit(fog, (0, 0))
            draw_center(f'DENSE FOG  {max(0, FOG_DURATION - self.weather_elapsed):.1f}s',
                        105, font, (48, 64, 78))

        elif kind == 'meteor':
            for meteor in self.meteors:
                meteor.draw(screen, self.camera_y, self.elapsed)
            if self.meteor_warning > 0:
                draw_center('METEOR SHOWER INCOMING!', 148, font, (148, 43, 32))
                draw_center(f'Get ready: {self.meteor_warning:.1f}s', 176,
                            small_font, (148, 43, 32))
            else:
                remaining = max(0, METEOR_WARNING_DURATION + METEOR_SHOWER_DURATION - self.weather_elapsed)
                draw_center(f'METEOR SHOWER  {remaining:.1f}s', 148, font, (158, 43, 25))

        elif kind == 'lightning':
            x = round(self.lightning_x)
            if self.lightning_warning > 0:
                warning = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                alpha = 70 + int(45 * (1 + math.sin(self.elapsed * 15)))
                pygame.draw.rect(warning, (255, 73, 50, alpha),
                                 (x - LIGHTNING_STRIKE_WIDTH // 2, 0,
                                  LIGHTNING_STRIKE_WIDTH, HEIGHT))
                screen.blit(warning, (0, 0))
                pygame.draw.line(screen, (237, 62, 53), (x, 0), (x, HEIGHT), 3)
                draw_center(f'LIGHTNING! DODGE THE RED LANE  {self.lightning_warning:.1f}s',
                            160, small_font, (169, 34, 33))
            elif self.lightning_strike > 0:
                glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                pygame.draw.rect(glow, (255, 239, 131, 90), (x - 38, 0, 76, HEIGHT))
                screen.blit(glow, (0, 0))
                points = [(x, 0)]
                for y in range(30, HEIGHT, 30):
                    points.append((x + (10 if (y // 30) % 2 else -10), y))
                points.append((x, HEIGHT))
                pygame.draw.lines(screen, (251, 202, 69), False, points, 19)
                pygame.draw.lines(screen, WHITE, False, points, 8)

    def draw(self):
        self.sky.draw(screen, self.camera_y, int(max(self.heights)), self.elapsed)
        for cloud in self.clouds:
            cloud.draw(screen, self.camera_y)
        for pickup in self.boosters:
            pickup.draw(screen, self.camera_y, self.elapsed)
        for bullet in self.bullets:
            bullet.draw(screen, self.camera_y)
        for spark_x, spark_y, timer, _ in self.hit_sparks:
            sx, sy = round(spark_x), round(spark_y - self.camera_y)
            radius = int(14 + (0.45 - timer) * 36)
            pygame.draw.circle(screen, (255, 220, 74), (sx, sy), radius, 3)
            pygame.draw.line(screen, WHITE, (sx-radius, sy), (sx+radius, sy), 3)
        for i, p in enumerate(self.players):
            sx, sy = round(p.x), round(p.y - self.camera_y)
            tint = (65, 135, 250) if i == 0 else (247, 136, 52)
            pygame.draw.rect(screen, tint, (sx - 3, sy - 3, 56, 56), 3, border_radius=10)
            p.draw(screen, self.camera_y)
            if self.vests[i]:
                pygame.draw.rect(screen, (42, 188, 140),
                                 (sx + 6, sy + 22, 38, 22), border_radius=6)
                pygame.draw.rect(screen, WHITE, (sx + 23, sy + 24, 5, 17))
            if self.guns[i] > 0:
                side = self.facing[i]
                pygame.draw.rect(screen, (60, 68, 92),
                                 (sx + (41 if side > 0 else -12), sy + 19, 21, 8), border_radius=2)
            if self.punch_animations[i] > 0:
                # Extended punching arm, glove, and impact burst, all animated.
                side = self.punch_directions[i]
                phase = self.punch_animations[i] / 0.34
                extension = int(25 * math.sin(math.pi * (1 - phase)))
                ax = sx + (44 if side > 0 else 6)
                ay = sy + 29
                fist_x = ax + side * (14 + extension)
                pygame.draw.line(screen, (251, 177, 116), (ax, ay), (fist_x, ay - 6), 9)
                pygame.draw.circle(screen, (242, 100, 65), (fist_x, ay - 6), 10)
                if extension > 15:
                    for ang in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
                        dx, dy = math.cos(ang), math.sin(ang)
                        px = fist_x + side * 9
                        py = ay - 6
                        pygame.draw.line(screen, (255, 222, 78),
                                         (round(px + dx*9), round(py + dy*9)),
                                         (round(px + dx*18), round(py + dy*18)), 3)
            name = small_font.render(self.names[i][:12], True, tint)
            screen.blit(name, name.get_rect(center=(sx + 25, sy - 18)))
            if self.pickup_message_timers[i] > 0:
                note = small_font.render(self.pickup_messages[i], True, tint)
                screen.blit(note, note.get_rect(center=(sx + 25, sy - 43)))
            if self.weather_protection[i] and self.weather_kind:
                pygame.draw.circle(screen, (80, 209, 181), (sx + 25, sy + 25), 33, 3)
        self.draw_weather()
        bar = pygame.Surface((WIDTH, 82), pygame.SRCALPHA)
        bar.fill((255, 255, 255, 225))
        screen.blit(bar, (0, 0))
        p1 = font.render(f'{self.names[0][:12]}: {self.heights[0]}', True, (35, 93, 195))
        p2 = font.render(f'{self.names[1][:12]}: {self.heights[1]}', True, (196, 93, 33))
        screen.blit(p1, (14, 7))
        screen.blit(p2, (WIDTH - p2.get_width() - 14, 7))
        hint = small_font.render('P1: A/D W jump F punch Q shoot     P2: Arrows Up jump Shift punch / shoot', True, (28, 66, 101))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 63)))
        footer = small_font.render(f'K: punch {"ON" if self.push_enabled else "OFF"}  '
                                   f'P1 ammo: {self.guns[0]} vest: {"YES" if self.vests[0] else "NO"}  '
                                   f'P2 ammo: {self.guns[1]} vest: {"YES" if self.vests[1] else "NO"}',
                                   True, (30, 64, 95))
        pygame.draw.rect(screen, WHITE, (0, HEIGHT - 31, WIDTH, 31))
        screen.blit(footer, footer.get_rect(center=(WIDTH // 2, HEIGHT - 16)))
        if self.over:
            pane = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pane.fill((20, 38, 68, 165))
            screen.blit(pane, (0, 0))
            draw_center(self.message, 255, medium_font)
            draw_center('R: rematch     M: menu', 320, font)
