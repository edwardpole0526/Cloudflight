"""Cooperative Level 1 with puzzles, disasters and rocket launch."""
from __future__ import annotations
from shared import *
from entities import Cloud
from sky import Sky
from tutorial import menu_background

class CoopPlayer:
    def __init__(self, idx, x, name):
        self.idx = idx
        self.x = float(x)
        self.y = 520.0 - PLAYER_SIZE[1]
        self.vy = 0.0
        self.ground = None
        self.name = name
        self.checkpoint_y = 520.0
        self.stun = 0.0
        self.rect = pygame.Rect(round(self.x), round(self.y), *PLAYER_SIZE)

    def update(self, dt, keys, jump, platforms, gates,
               speed_multiplier=1.0, wind_speed=0.0):
        self.stun = max(0, self.stun - dt)
        if self.idx == 0:
            direction = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        else:
            direction = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        if self.stun <= 0:
            self.x += (direction * 300.0 * speed_multiplier + wind_speed) * dt
        self.x = max(9, min(WIDTH - PLAYER_SIZE[0] - 9, self.x))
        # The two routes each have safe ledges; moving across lanes is possible.
        previous_y = self.y
        old_bottom = previous_y + PLAYER_SIZE[1]
        if self.ground is not None:
            if self.x + PLAYER_SIZE[0] <= self.ground.left + 8 or self.x >= self.ground.right - 8:
                self.ground = None
            elif jump:
                self.vy = -745.0
                self.ground = None
            else:
                self.y = self.ground.top - PLAYER_SIZE[1]
                self.vy = 0.0
        if self.ground is None:
            self.vy = min(1100.0, self.vy + 1770.0 * dt)
            self.y += self.vy * dt
            new_rect = pygame.Rect(round(self.x), round(self.y), *PLAYER_SIZE)
            # Energy gates are physically solid only for their assigned player.
            for gate in gates:
                if gate['open'] or self.idx not in gate['blocked']:
                    continue
                r = gate['rect']
                if new_rect.colliderect(r):
                    if self.vy < 0 and previous_y >= r.bottom - 3:
                        self.y = float(r.bottom)
                        self.vy = max(0.0, self.vy)
                    elif self.vy >= 0 and old_bottom <= r.top + 3:
                        self.y = float(r.top - PLAYER_SIZE[1])
                        self.vy = 0.0
                        self.ground = r
                    new_rect.y = round(self.y)
            if self.vy >= 0 and self.ground is None:
                for platform in platforms:
                    if (old_bottom <= platform.top + 3
                        and self.y + PLAYER_SIZE[1] >= platform.top
                        and self.x + PLAYER_SIZE[0] > platform.left + 12
                        and self.x < platform.right - 12):
                        self.y = platform.top - PLAYER_SIZE[1]
                        self.ground = platform
                        self.vy = 0.0
                        if platform.top < self.checkpoint_y:
                            self.checkpoint_y = float(platform.top)
                        break
        self.rect.topleft = round(self.x), round(self.y)

    def draw(self, camera_y, palette):
        x, y = round(self.x), round(self.y - camera_y)
        # Distinctly colored avatars even if player.png exists.
        pygame.draw.ellipse(screen, (35, 70, 105), (x + 6, y + 43, 40, 8))
        pygame.draw.rect(screen, palette, (x + 9, y + 22, 32, 27), border_radius=7)
        pygame.draw.circle(screen, (255, 216, 171), (x + 25, y + 13), 13)
        pygame.draw.circle(screen, (38, 56, 79), (x + 20, y + 11), 2)
        pygame.draw.circle(screen, (38, 56, 79), (x + 30, y + 11), 2)
        pygame.draw.line(screen, (38, 56, 79), (x + 20, y + 18), (x + 30, y + 18), 2)
        pygame.draw.rect(screen, (241, 247, 255), (x + 8, y + 43, 13, 7), border_radius=2)
        pygame.draw.rect(screen, (241, 247, 255), (x + 29, y + 43, 13, 7), border_radius=2)
        label = small_font.render('P' + str(self.idx + 1), True, (23, 52, 83))
        screen.blit(label, (x + 13, y - 23))


class CoopLevelGame:
    """Hand-built cooperative Level 1: two key-controlled players, shared puzzles."""
    FINISH_Y = -1020
    COLORS = ((232, 96, 113), (70, 161, 238))

    def __init__(self, name1='Player 1', name2='Player 2'):
        self.names = (name1, name2)
        self.sky = Sky()
        self.reset()

    def reset(self):
        self.players = [CoopPlayer(0, 163, self.names[0]),
                        CoopPlayer(1, 573, self.names[1])]
        self.camera_y = 0.0
        self.elapsed = 0.0
        self.finished = False
        self.launching = False
        self.launch_time = 0.0
        self.finish_hold = 0.0
        self.show_help = False
        self.messages = []
        self.game_over = False
        self.game_over_reason = ''
        # Level 1 has natural disasters, never power-up/items.
        self.weather_kind = None
        self.last_weather = None
        self.weather_timer = random.uniform(11.0, 17.0)
        self.weather_elapsed = 0.0
        self.flood_height = 0.0
        self.meteors = []
        self.meteor_warning = 0.0
        self.meteor_spawn_timer = 0.0
        self.lightning_x = 400
        self.lightning_warning = 0.0
        self.lightning_strike = 0.0
        self.rain_drops = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                            random.uniform(460, 790)) for _ in range(100)]
        self.snow_flakes = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                             random.uniform(30, 90)) for _ in range(90)]
        self.platforms = []
        # Zigzag paths switch sides. The center crossover levels make
        # cooperation necessary instead of two straight vertical ladders.
        left_x = [84, 124, 185, 246, 198, 125, 86, 146, 222, 250, 176, 91, 154, 206, 142]
        right_x = [506, 474, 411, 348, 386, 462, 510, 449, 367, 320, 386, 478, 425, 379, 468]
        self.tiers = []
        for i in range(15):
            y = 520 - 110 * i
            left = pygame.Rect(left_x[i], y, 216, 22)
            right = pygame.Rect(right_x[i], y, 216, 22)
            self.tiers.append((left, right))
            self.platforms.extend((left, right))
        # Additional center islands are stepping stones for switching lanes.
        self.crossovers = [pygame.Rect(320, 190, 160, 22),
                           pygame.Rect(324, -250, 158, 22),
                           pygame.Rect(323, -690, 165, 22)]
        self.platforms.extend(self.crossovers)
        self.level_cloud_sprites = {
            name: pygame.transform.smoothscale(CLOUD_SPRITES[name], (246, 90))
            for name in ('normal', 'moving')
        }
        self.players[0].ground = self.tiers[0][0]
        self.players[1].ground = self.tiers[0][1]
        # Step 1: both stand on the ground switches to open a shared ceiling.
        # Step 2: P1 must CROSS RIGHT to open the blue player's passage.
        # Step 3: P2 must CROSS LEFT to open the red player's passage.
        # A horizontal gate is solid only for the player(s) listed as blocked.
        self.gates = [
            {'name': 'Twin switches', 'rect': pygame.Rect(10, 324, 780, 18),
             'blocked': (0, 1), 'open': False, 'color': (244, 201, 71)},
            {'name': 'Blue lane', 'rect': pygame.Rect(10, -116, 780, 18),
             'blocked': (1,), 'open': False, 'color': (68, 150, 244)},
            {'name': 'Red lane', 'rect': pygame.Rect(10, -556, 780, 18),
             'blocked': (0,), 'open': False, 'color': (236, 96, 116)},
        ]
        self.buttons = [pygame.Rect(165, 405, 80, 8), pygame.Rect(562, 405, 80, 8)]
        self.button_held = [False, False]
        # Levers are mounted ON their supporting cloud, not at floating coordinates.
        lever1_cloud = self.tiers[5][1]
        lever2_cloud = self.tiers[9][0]
        self.levers = [
            {'rect': pygame.Rect(lever1_cloud.centerx - 16, lever1_cloud.top - 38, 32, 38),
             'player': 0, 'gate': 1, 'used': False, 'label': 'P1: E'},
            {'rect': pygame.Rect(lever2_cloud.centerx - 16, lever2_cloud.top - 38, 32, 38),
             'player': 1, 'gate': 2, 'used': False, 'label': 'P2: ENTER'},
        ]
        # Each laser has a base at BOTH ends, bolted to the same cloud.
        trap1_cloud = self.tiers[8][0]
        trap2_cloud = self.tiers[12][1]
        self.traps = [
            {'rect': pygame.Rect(trap1_cloud.left + 25, trap1_cloud.top - 29,
                                 trap1_cloud.w - 50, 10), 'phase': .0, 'base': trap1_cloud},
            {'rect': pygame.Rect(trap2_cloud.left + 25, trap2_cloud.top - 29,
                                 trap2_cloud.w - 50, 10), 'phase': 1.75, 'base': trap2_cloud},
        ]
        self.trap_invulnerability = [0.0, 0.0]
        self.last_message = 'Both players must reach the launch pads!'
        self.message_timer = 4.0
        self.pads = [pygame.Rect(145, self.FINISH_Y - 5, 108, 10),
                     pygame.Rect(546, self.FINISH_Y - 5, 108, 10)]

    def alert(self, msg):
        self.last_message = msg
        self.message_timer = 2.7

    def interact(self, idx):
        if self.finished:
            return
        player = self.players[idx]
        for lever in self.levers:
            if lever['used'] or lever['player'] != idx:
                continue
            r = lever['rect']
            if abs(player.rect.centerx - r.centerx) <= 77 and abs(player.rect.centery - r.centery) <= 78:
                lever['used'] = True
                self.gates[lever['gate']]['open'] = True
                self.alert(f"{self.names[idx]} pulled the lever! Other route unlocked.")
                return
        self.alert('Stand next to your colored lever and press the interact key.')

    def fail(self, reason):
        """Freeze the attempt and show Game Over; both players restart with R."""
        if self.game_over or self.launching or self.finished:
            return
        self.game_over = True
        self.game_over_reason = reason
        self.finish_hold = 0.0

    def update_weather(self, dt):
        """One natural disaster at a time in Level Mode. No gear/items spawn."""
        if self.weather_kind is None:
            self.weather_timer -= dt
            if self.weather_timer <= 0:
                kinds = [k for k in ('rain', 'snow', 'meteor', 'lightning', 'fog', 'wind')
                         if k != self.last_weather]
                self.weather_kind = random.choice(kinds)
                self.last_weather = self.weather_kind
                self.weather_elapsed = 0.0
                if self.weather_kind == 'meteor':
                    self.meteor_warning = METEOR_WARNING_DURATION
                    self.meteor_spawn_timer = 0.1
                    self.meteors.clear()
                if self.weather_kind == 'lightning':
                    self.lightning_x = max(45, min(WIDTH - 45,
                        random.choice(self.players).rect.centerx))
                    self.lightning_warning = LIGHTNING_WARNING_DURATION
                    self.lightning_strike = 0.0
            return
        self.weather_elapsed += dt
        kind = self.weather_kind
        duration = {
            'rain': RAIN_DURATION, 'snow': SNOW_DURATION,
            'meteor': METEOR_WARNING_DURATION + METEOR_SHOWER_DURATION,
            'lightning': LIGHTNING_WARNING_DURATION + LIGHTNING_STRIKE_DURATION,
            'fog': FOG_DURATION, 'wind': WIND_DURATION
        }[kind]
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
                for meteor in self.meteors:
                    meteor.update(dt)
                    if any(player.rect.colliderect(meteor.rect) for player in self.players):
                        self.fail('HIT BY A METEOR!')
                        break
                self.meteors = [m for m in self.meteors if not m.gone(self.camera_y)]
        elif kind == 'lightning':
            if self.lightning_warning > 0:
                self.lightning_warning = max(0.0, self.lightning_warning - dt)
                if self.lightning_warning == 0:
                    self.lightning_strike = LIGHTNING_STRIKE_DURATION
            elif self.lightning_strike > 0:
                self.lightning_strike = max(0.0, self.lightning_strike - dt)
                lane = pygame.Rect(round(self.lightning_x) - LIGHTNING_STRIKE_WIDTH // 2,
                                   -100000, LIGHTNING_STRIKE_WIDTH, 200000)
                if any(p.rect.colliderect(lane) for p in self.players):
                    self.fail('STRUCK BY LIGHTNING!')
        if self.weather_elapsed >= duration:
            self.weather_kind = None
            self.weather_elapsed = 0.0
            self.weather_timer = random.uniform(11.0, 17.0)
            self.flood_height = 0.0
            self.meteors.clear()
            self.meteor_warning = 0.0
            self.lightning_warning = 0.0
            self.lightning_strike = 0.0

    def draw_weather(self):
        """Match the same rain, snow, wind, fog, lightning and meteor visuals as multiplayer."""
        kind = self.weather_kind
        if kind == 'rain':
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((30, 65, 115, 40))
            screen.blit(veil, (0, 0))
            for x, y, _ in self.rain_drops:
                pygame.draw.line(screen, (184, 220, 255), (int(x), int(y)),
                                 (int(x) - 7, int(y) + 17), 2)
            water_top = HEIGHT - round(self.flood_height)
            if water_top < HEIGHT:
                water = pygame.Surface((WIDTH, HEIGHT - water_top), pygame.SRCALPHA)
                water.fill((29, 114, 209, 200))
                screen.blit(water, (0, water_top))
                wave = [(x, water_top + round(5 * math.sin(x * .045 + self.elapsed * 5)))
                        for x in range(0, WIDTH + 1, 8)]
                pygame.draw.lines(screen, (198, 237, 255), False, wave, 3)
            draw_center('FLOOD! KEEP CLIMBING', 150, font, WHITE)
        elif kind == 'snow':
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((202, 226, 251, 70))
            screen.blit(veil, (0, 0))
            for platform in self.platforms:
                y = round(platform.top - self.camera_y)
                if -20 < y < HEIGHT + 20:
                    pygame.draw.line(screen, (220, 247, 255),
                                     (platform.left + 8, y - 2),
                                     (platform.right - 8, y - 2), 4)
            for x, y, _ in self.snow_flakes:
                pygame.draw.circle(screen, WHITE, (int(x), int(y)), 2)
            draw_center('SNOW: PLAYERS SLOWED', 150, font, (27, 78, 125))
        elif kind == 'wind':
            for j in range(22):
                y = 75 + (j * 41) % (HEIGHT - 105)
                x = round((j * 101 - self.elapsed * 150) % (WIDTH + 110))
                pygame.draw.line(screen, (198, 225, 245), (x, y),
                                 (x - 40 - j % 3 * 10, y), 2)
            draw_center('WIND FROM RIGHT', 150, font, (26, 57, 97))
        elif kind == 'fog':
            fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fog.fill((230, 236, 243, FOG_OPACITY))
            screen.blit(fog, (0, 0))
            draw_center('DENSE FOG', 145, font, (48, 64, 78))
        elif kind == 'meteor':
            for meteor in self.meteors:
                meteor.draw(screen, self.camera_y, self.elapsed)
            if self.meteor_warning > 0:
                draw_center(f'METEOR SHOWER INCOMING! {self.meteor_warning:.1f}s',
                            148, font, (148, 43, 32))
            else:
                remaining = max(0.0, METEOR_WARNING_DURATION + METEOR_SHOWER_DURATION
                                - self.weather_elapsed)
                draw_center(f'METEOR SHOWER  {remaining:.1f}s', 148, font, (158, 43, 25))
        elif kind == 'lightning':
            x = round(self.lightning_x)
            if self.lightning_warning > 0:
                warn = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                pygame.draw.rect(warn, (255, 73, 50, 115),
                    (x - LIGHTNING_STRIKE_WIDTH // 2, 0, LIGHTNING_STRIKE_WIDTH, HEIGHT))
                screen.blit(warn, (0, 0))
                pygame.draw.line(screen, (237, 62, 53), (x, 0), (x, HEIGHT), 3)
                draw_center(f'LIGHTNING! DODGE LANE {self.lightning_warning:.1f}s',
                            150, small_font, (169, 34, 33))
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

    def update(self, dt, jumps):
        if self.finished or self.game_over:
            return
        if self.launching:
            self.launch_time += dt
            if self.launch_time >= 3.4:
                self.launching = False
                self.finished = True
            return
        self.elapsed += dt
        self.message_timer = max(0.0, self.message_timer - dt)
        self.update_weather(dt)
        if self.game_over:
            return
        keys = pygame.key.get_pressed()
        # Weather slows players rather than clouds. Horizontal wind pushes both left.
        for idx, p in enumerate(self.players):
            self.trap_invulnerability[idx] = max(0, self.trap_invulnerability[idx] - dt)
            p.update(dt, keys, jumps[idx], self.platforms, self.gates,
                     speed_multiplier=SNOW_MOVE_MULTIPLIER if self.weather_kind == 'snow' else 1.0,
                     wind_speed=-WIND_PUSH_SPEED if self.weather_kind == 'wind' else 0.0)

        # Both pressure plates must be occupied simultaneously, then stay unlocked.
        self.button_held = []
        for idx, r in enumerate(self.buttons):
            p = self.players[idx].rect
            self.button_held.append(p.bottom >= r.top - 8 and p.bottom <= r.top + 25
                                    and p.right > r.left and p.left < r.right)
        if not self.gates[0]['open'] and all(self.button_held):
            self.gates[0]['open'] = True
            self.alert('BOTH BUTTONS PRESSED! LOWER FORCEFIELD DISABLED')

        for trap in self.traps:
            activated = (self.elapsed + trap['phase']) % 4.0 < 2.1
            if not activated:
                continue
            for idx, p in enumerate(self.players):
                if p.rect.colliderect(trap['rect']):
                    self.fail(f'{self.names[idx]} HIT A LASER!')
                    return

        # A player falling below the visible world loses the attempt.
        # Restart BOTH players, including all buttons, levers and gates.
        for idx, p in enumerate(self.players):
            if p.y > 565 or p.y - self.camera_y > HEIGHT + 65:
                self.fail(f'{self.names[idx]} FELL!')
                return

        # Keep two players reasonably visible without killing the trailing player.
        highest_y = min(p.y for p in self.players)
        lowest_y = max(p.y for p in self.players)
        desired = highest_y - HEIGHT * 0.29
        min_camera = lowest_y - (HEIGHT - 130)
        desired = max(desired, min_camera)
        if desired < self.camera_y:
            self.camera_y += (desired - self.camera_y) * min(1, dt * 6)

        # Flood is a lethal screen-space hazard; either player's death ends the run.
        if self.weather_kind == 'rain':
            water_top = HEIGHT - self.flood_height
            if any(p.rect.bottom - self.camera_y >= water_top for p in self.players):
                self.fail('DROWNED IN FLOODWATER!')
                return

        # Finish requires both players together on distinct launch pads.
        reached = []
        for idx, p in enumerate(self.players):
            pad = self.pads[idx]
            reached.append(p.ground is not None and abs(p.rect.bottom - self.FINISH_Y) <= 3
                           and p.rect.centerx >= pad.left and p.rect.centerx <= pad.right)
        if all(reached) and all(g['open'] for g in self.gates):
            self.finish_hold += dt
            if self.finish_hold >= 1.25:
                self.launching = True
                self.launch_time = 0.0
                self.alert('IGNITION! BOTH ASTRONAUTS LAUNCHING INTO SPACE!')
        else:
            self.finish_hold = 0.0

    def draw(self):
        # In the upper region the sky shifts into outer-space blue.
        altitude = max(0, int(-self.camera_y))
        self.sky.draw(screen, self.camera_y, altitude, self.elapsed)
        if altitude > 520:
            alpha = min(150, int((altitude - 520) * .16))
            tint = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            tint.fill((18, 20, 70, alpha))
            screen.blit(tint, (0, 0))
            for n in range(55):
                sx = (n * 193 + 73) % WIDTH
                sy = (n * 111 + 45 - int(self.camera_y * .14)) % HEIGHT
                pygame.draw.circle(screen, (230, 239, 255), (sx, sy), 1 + n % 2)

        # Reuse the actual Endless/Multiplayer antialiased transparent
        # cloud sprites, rather than drawing separate level-only ovals.
        for idx, platform in enumerate(self.platforms):
            yy = round(platform.top - self.camera_y - 35 + 2 * math.sin(self.elapsed * 1.7 + idx))
            if -115 < yy < HEIGHT + 85:
                sprite = self.level_cloud_sprites['moving' if idx % 4 == 1 else 'normal']
                screen.blit(sprite, (platform.x - 15, yy))

        # Mark twin floor buttons. Each player owns one button.
        for idx, r in enumerate(self.buttons):
            color = (73, 211, 138) if self.button_held[idx] or self.gates[0]['open'] else (255, 191, 75)
            rr = r.move(0, -round(self.camera_y))
            pygame.draw.rect(screen, (52, 67, 84), rr.inflate(10, 6), border_radius=5)
            pygame.draw.rect(screen, color, rr, border_radius=4)
            if -40 < rr.y < HEIGHT + 40:
                label = small_font.render('STAND HERE', True, (39, 67, 92))
                screen.blit(label, (rr.centerx - label.get_width() / 2, rr.y - 34))

        for gate in self.gates:
            if gate['open']:
                continue
            r = gate['rect'].move(0, -round(self.camera_y))
            if r.bottom < -50 or r.top > HEIGHT + 50:
                continue
            beam = pygame.Surface((r.w, r.h + 12), pygame.SRCALPHA)
            beam.fill((*gate['color'], 100))
            screen.blit(beam, (r.left, r.top - 6))
            pygame.draw.rect(screen, gate['color'], r, border_radius=6)
            for x in range(r.left, r.right, 24):
                pygame.draw.circle(screen, WHITE, (x + 6, r.centery), 2)

        for lever in self.levers:
            rr = lever['rect'].move(0, -round(self.camera_y))
            if rr.bottom < -50 or rr.top > HEIGHT + 50:
                continue
            color = (92, 215, 140) if lever['used'] else self.COLORS[lever['player']]
            pygame.draw.rect(screen, (54, 81, 104),
                             (rr.centerx - 9, rr.top + 13, 18, rr.height - 13), border_radius=4)
            pygame.draw.rect(screen, (42, 62, 89),
                             (rr.centerx - 17, rr.bottom - 5, 34, 6), border_radius=3)
            pygame.draw.line(screen, color, (rr.centerx, rr.top + 18),
                             (rr.centerx + (11 if lever['used'] else -11), rr.top - 8), 6)
            pygame.draw.circle(screen, color,
                               (rr.centerx + (11 if lever['used'] else -11), rr.top - 8), 7)
            label = small_font.render(lever['label'], True, (31, 61, 95))
            screen.blit(label, (rr.centerx - label.get_width() // 2, rr.top - 41))

        for trap in self.traps:
            r = trap['rect'].move(0, -round(self.camera_y))
            if not -30 < r.y < HEIGHT + 30:
                continue
            active = (self.elapsed + trap['phase']) % 4.0 < 2.1
            mount_y = round(trap['base'].top - self.camera_y)
            post_height = max(12, mount_y - r.top)
            pygame.draw.rect(screen, (139, 47, 75),
                             (r.x - 8, r.top, 10, post_height), border_radius=3)
            pygame.draw.rect(screen, (139, 47, 75),
                             (r.right - 2, r.top, 10, post_height), border_radius=3)
            pygame.draw.circle(screen, (65, 73, 94), (r.left - 3, mount_y), 6)
            pygame.draw.circle(screen, (65, 73, 94), (r.right + 3, mount_y), 6)
            if active:
                pygame.draw.rect(screen, (254, 75, 105), r.inflate(0, 5), border_radius=5)
                pygame.draw.line(screen, WHITE, (r.left, r.centery), (r.right, r.centery), 2)
            else:
                pygame.draw.line(screen, (190, 103, 117), (r.left, r.centery), (r.right, r.centery), 2)

        for idx, pad in enumerate(self.pads):
            r = pad.move(0, -round(self.camera_y))
            if -45 < r.y < HEIGHT + 40:
                pygame.draw.ellipse(screen, (243, 214, 97), (r.x, r.y - 8, r.w, 18))
                pygame.draw.ellipse(screen, WHITE, (r.x + 9, r.y - 12, r.w - 18, 7), 2)
                label = small_font.render('LAUNCH PAD P' + str(idx + 1), True, WHITE)
                screen.blit(label, (r.centerx - label.get_width() // 2, r.y - 53))

        for idx, p in enumerate(self.players):
            p.draw(self.camera_y, self.COLORS[idx])

        self.draw_weather()

        # HUD fixed to screen, outside the scrolling world.
        hud = pygame.Surface((WIDTH - 24, 77), pygame.SRCALPHA)
        hud.fill((255, 255, 255, 224))
        screen.blit(hud, (12, 10))
        upper = font.render('LEVEL 1 / 20     THE CROSSOVER MISSION', True, (24, 57, 100))
        screen.blit(upper, (26, 13))
        status = small_font.render('Twin buttons: ' + ('OPEN' if self.gates[0]['open'] else 'LOCKED')
            + '   Blue: ' + ('OPEN' if self.gates[1]['open'] else 'LOCKED')
            + '   Red: ' + ('OPEN' if self.gates[2]['open'] else 'LOCKED'), True, (42, 85, 117))
        screen.blit(status, (26, 51))
        hint = small_font.render('H: guide', True, (33, 91, 129))
        screen.blit(hint, (WIDTH - hint.get_width() - 35, 51))
        if self.message_timer > 0:
            label = small_font.render(self.last_message, True, (25, 63, 101))
            panel = pygame.Surface((min(WIDTH - 24, label.get_width() + 30), 31), pygame.SRCALPHA)
            panel.fill((255, 255, 255, 229))
            px = (WIDTH - panel.get_width()) // 2
            screen.blit(panel, (px, 97))
            screen.blit(label, (WIDTH // 2 - label.get_width() // 2, 103))
        if self.finish_hold > 0:
            draw_center(f'LAUNCHING IN {max(0, 1.25 - self.finish_hold):.1f}s', HEIGHT - 100, font, (245, 221, 90))
        if self.show_help and not self.finished:
            panel = pygame.Surface((WIDTH - 70, 119), pygame.SRCALPHA)
            panel.fill((22, 47, 78, 215))
            screen.blit(panel, (35, HEIGHT - 133))
            lines = [
                'CO-OP: P1 A/D + W to jump + E for lever     P2 Arrows + Enter for lever',
                '1: Hold BOTH buttons. 2: P1 CROSS RIGHT to pull lever for P2.',
                '3: P2 CROSS LEFT to pull lever for P1. Time the red lasers!',
                'Falling, laser hits and lethal disasters = Game Over. R to retry.',
            ]
            for i, line in enumerate(lines):
                img = small_font.render(line, True, WHITE)
                screen.blit(img, (50, HEIGHT - 120 + i * 27))
        if self.game_over:
            # Match the established Endless/Multiplayer game-over presentation.
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((14, 32, 65, 185))
            screen.blit(overlay, (0, 0))
            draw_center('GAME OVER', 225, big_font, WHITE)
            draw_center(self.game_over_reason, 302, font, (255, 214, 180))
            draw_center('R: RESTART LEVEL 1', 365, font, WHITE)
            draw_center('M / ESC: LEVEL SELECT', 406, small_font, WHITE)
            return

        if self.launching:
            # Two-player rocket liftoff animation, then reveal the completion screen.
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((7, 12, 43, 230))
            screen.blit(veil, (0, 0))
            for n in range(75):
                sx = (n * 113 + 17) % WIDTH
                sy = (n * 89 + 51 + int(self.launch_time * 34)) % HEIGHT
                pygame.draw.circle(screen, WHITE, (sx, sy), 1 + n % 2)
            rocket_x = WIDTH // 2
            rocket_y = round(HEIGHT + 110 - self.launch_time * 225)
            # Engine flame length grows with speed.
            flame = round(50 + 13 * math.sin(self.launch_time * 23))
            pygame.draw.polygon(screen, (255, 131, 46),
                                [(rocket_x - 22, rocket_y + 65),
                                 (rocket_x, rocket_y + 65 + flame),
                                 (rocket_x + 22, rocket_y + 65)])
            pygame.draw.polygon(screen, (255, 225, 118),
                                [(rocket_x - 11, rocket_y + 64),
                                 (rocket_x, rocket_y + 64 + int(flame * .68)),
                                 (rocket_x + 11, rocket_y + 64)])
            pygame.draw.rect(screen, (238, 248, 255),
                             (rocket_x - 38, rocket_y - 85, 76, 155), border_radius=30)
            pygame.draw.polygon(screen, (240, 97, 111),
                                [(rocket_x - 38, rocket_y - 59),
                                 (rocket_x, rocket_y - 122),
                                 (rocket_x + 38, rocket_y - 59)])
            pygame.draw.polygon(screen, (225, 92, 108),
                                [(rocket_x - 36, rocket_y + 38),
                                 (rocket_x - 63, rocket_y + 74),
                                 (rocket_x - 31, rocket_y + 64)])
            pygame.draw.polygon(screen, (68, 151, 220),
                                [(rocket_x + 36, rocket_y + 38),
                                 (rocket_x + 63, rocket_y + 74),
                                 (rocket_x + 31, rocket_y + 64)])
            for off, shade in [(-19, self.COLORS[0]), (19, self.COLORS[1])]:
                pygame.draw.circle(screen, (48, 95, 135), (rocket_x + off, rocket_y - 20), 17)
                pygame.draw.circle(screen, shade, (rocket_x + off, rocket_y - 20), 12)
            draw_center('LIFTOFF! BOTH PLAYERS ON BOARD', 125, font, WHITE)
            draw_center('HEADING TO OUTER SPACE', 164, small_font, (203, 231, 255))
            return

        if self.finished:
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((6, 15, 55, 220))
            screen.blit(veil, (0, 0))
            draw_center('LEVEL 1 COMPLETE!', 217, big_font, (255, 225, 111))
            draw_center('Both astronauts made it into outer space!', 295, font)
            draw_center('Level 2 is coming soon', 360, medium_font)
            draw_center('R: replay     M: level select', 435, font)


def draw_level_select(game):
    menu_background(game)
    veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    veil.fill((18, 35, 73, 190))
    screen.blit(veil, (0, 0))
    draw_center('CLOUDFLIGHT: LEVELS', 65, medium_font)
    draw_center('20 levels planned  |  Level 1 playable', 106, small_font)
    for n in range(1, 21):
        row = (n - 1) // 5
        column = (n - 1) % 5
        rect = pygame.Rect(81 + column * 131, 157 + row * 78, 111, 57)
        color = (243, 219, 120) if n == 1 else (120, 141, 168)
        pygame.draw.rect(screen, color, rect, border_radius=10)
        title = font.render(f'{n:02d}' if n == 1 else f'{n:02d}  X', True, (32, 59, 95))
        screen.blit(title, title.get_rect(center=rect.center))
    draw_center('LEVEL 01: THE LAUNCH CORRIDOR', 490, font)
    draw_center('P1: A / D, W, E lever  |  P2: Arrows, Enter lever', 522, small_font)
    draw_center('Enter / 1 / click 01: play  |  H in game: help  |  Esc: back', 553, small_font)
