"""Endless game mode, events, cosmetics and Cloud Shop."""
from __future__ import annotations
from shared import *
from entities import *
from sky import Sky

class Game:
    def __init__(self):
        self.sky = Sky()
        self.reset()

    def reset(self):
        self.player = Player()
        start = Cloud(300, 520, "normal")
        self.clouds = [start]
        self.boosters = []
        self.powerups_by_cloud = {}
        self.coins = []
        self.money = 0  # Coins reset for every new run
        self.magnet_time = 0.0
        self.counter_items = set()
        self.guard_bird = False
        self.inventory_open = True
        self.bird_battle = None  # Animated fight between pet and enemy
        self.racket_swing_time = 0.0
        self.racket_swing_direction = 1
        self.counter_effects = set()  # Currently protected disaster events
        self.effect_flash = 0.0
        self.effect_name = ""
        self.shop_tab = "cosmetics"
        self.cosmetics = set()
        self.equipped_cosmetic = None
        self.shop_message = ""
        self.recorded = False
        self.save_error = None
        self.highest = start
        self.player.grounded_on = start
        self.camera_y = 0.0
        self.start_bottom = self.player.y + PLAYER_SIZE[1]
        self.score = 0
        self.best_height = 0
        self.elapsed = 0.0
        self.birds = []
        self.bird_timer = 4.0
        self.planes = []
        self.plane_timer = 8.0
        self.stars = []
        self.star_timer = 12.0
        self.meteors = []
        self.meteor_warning = 0.0
        self.meteor_shower_time = 0.0
        self.meteor_spawn_timer = 0.0
        self.lightning_warning = 0.0
        self.lightning_strike = 0.0
        self.lightning_x = WIDTH // 2
        self.lightning_hit = False
        self.fog_time = 0.0
        self.fog_protected = False
        self.meteor_protected = False
        self.wind_protected = False
        # Only one disaster event may run at a time.
        self.active_weather = {}  # disaster name -> elapsed seconds
        self.weather_timer = random.uniform(13.0, 19.0)
        self.flood_height = 0.0
        self.last_weather = None
        self.snow_protected = False
        self.flood_protected = False
        self.rain_drops = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                            random.uniform(460, 790)) for _ in range(110)]
        self.snow_flakes = [(random.randrange(WIDTH), random.randrange(HEIGHT),
                             random.uniform(30, 90), random.uniform(0, 6.28))
                            for _ in range(95)]
        self.game_over_reason = ""
        self.hit_cooldown = 0.0
        self.game_over = False
        self.paused = False
        self.generate_clouds()

    def generate_clouds(self):
        # Neighbouring platforms remain within jumpable height and width.
        while self.highest.y > self.camera_y - 300:
            previous = self.highest
            x = max(20, min(WIDTH - PLATFORM_WIDTH - 20,
                            previous.x + random.randint(-125, 125)))
            y = previous.y - random.randint(75, 102)
            # Charged clouds target the previous platform. Keep their positions
            # close enough that jumping to the charged cloud is a real escape.
            can_charge = previous.kind != "charged" and previous is not self.clouds[0]
            if can_charge and random.random() < CHARGED_CLOUD_SPAWN_CHANCE:
                kind = "charged"
                x = max(20, min(WIDTH - PLATFORM_WIDTH - 20,
                                previous.x + random.randint(-65, 65)))
            else:
                kind = random.choices(["normal", "moving", "storm"],
                                      weights=[65, 22, 13])[0]
            new_cloud = Cloud(x, y, kind)
            if kind == "charged":
                new_cloud.target_cloud = previous
            self.clouds.append(new_cloud)
            self.highest = new_cloud
            if random.random() < COIN_SPAWN_RATE:
                self.coins.append(Coin(new_cloud))
            # Exactly one item per cloud: counter equipment is exceptionally rare.
            roll = random.random()
            if roll < COUNTER_DROP_RATE:
                kind_boost = random.choice(tuple(COUNTER_ITEMS))
            elif roll < COUNTER_DROP_RATE + POWERUP_SPAWN_RATE:
                kind_boost = random.choices(
                    ["rocket", "magnet"], weights=[60, 40]
                )[0]
            else:
                kind_boost = None
            if kind_boost:
                powerup = Booster(new_cloud, kind_boost)
                self.boosters.append(powerup)
                self.powerups_by_cloud[new_cloud] = powerup

    def has_counter(self, kind):
        return kind in self.counter_items

    def activate_counter(self, item, event):
        """Spend one counter. Its protection continues until this event ends."""
        if event in self.counter_effects:
            return True
        if item not in self.counter_items:
            return False
        self.counter_items.remove(item)
        self.counter_effects.add(event)
        self.effect_name = item
        self.effect_flash = 1.5
        self.player.boost_text = f"{COUNTER_ITEMS[item][0].upper()} ACTIVATED!"
        self.player.boost_message_time = 1.8
        return True

    def use_gear(self):
        """G activates the appropriate stored gear. No automatic consumption."""
        if self.paused or self.game_over:
            return

        def feedback(message):
            self.player.boost_text = message
            self.player.boost_message_time = 1.5

        # Shooting stars are handled AUTOMATICALLY in update().
        # Other gear remains manual via G.
        nearby_birds = [bird for bird in self.birds if not bird.hit
                        and abs(bird.rect.centerx - self.player.rect.centerx) < 240
                        and abs(bird.rect.centery - self.player.rect.centery) < 150]
        if nearby_birds and "whistle" in self.counter_items and not self.guard_bird:
            target = min(nearby_birds, key=lambda b: abs(b.rect.centerx-self.player.rect.centerx))
            self.counter_items.remove("whistle")
            self.birds.remove(target)
            self.guard_bird = True
            feedback("BIRD TAMED! WILL BLOCK THE NEXT BIRD!")
            return

        # One charge protects for the current matching weather event.
        weather_gear = (("meteor", "umbrella"), ("rain", "boat"),
                        ("lightning", "rod"), ("snow", "coat"),
                        ("wind", "shoes"), ("fog", "binoculars"))
        for event, item in weather_gear:
            if self.weather_active(event) and self.activate_counter(item, event):
                if event == "meteor": self.meteor_protected = True
                elif event == "rain": self.flood_protected = True
                elif event == "snow": self.snow_protected = True
                elif event == "wind": self.wind_protected = True
                elif event == "fog": self.fog_protected = True
                return

        # Purple charged clouds have their own timing, independent of weather.
        if "rod" in self.counter_items and any(
            c.kind == "charged" and c.charge_state in ("warning", "striking")
            for c in self.clouds
        ):
            if self.activate_counter("rod", "charged"):
                return

        if "whistle" in self.counter_items and self.birds:
            feedback("MOVE CLOSER TO A BIRD, THEN PRESS G")
        else:
            feedback("NO MATCHING GEAR TO USE RIGHT NOW")

    def buy(self, item):
        if item in COUNTER_ITEMS:
            label, disaster, cost, effect = COUNTER_ITEMS[item]
            if item in self.counter_items:
                self.shop_message = f"Already carrying: {label}"
            elif self.money < cost:
                self.shop_message = f"Need {cost} coins for {label}."
            else:
                self.money -= cost
                self.counter_items.add(item)
                self.shop_message = f"Bought {label}: one use!"
            return
        cost = SHOP_PRICES.get(item)
        if cost is None:
            return
        if item in self.cosmetics:
            self.equipped_cosmetic = item
            self.shop_message = f"Equipped {item.upper()}!"
            return
        if self.money < cost:
            self.shop_message = f"Not enough coins! Need {cost}."
            return
        self.money -= cost
        self.cosmetics.add(item)
        self.equipped_cosmetic = item
        self.shop_message = f"Purchased and equipped {item.upper()}!"

    def draw_shop(self):
        # The shop is paused while open. TAB switches between two compact pages.
        self.draw()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 247))
        screen.blit(overlay, (0, 0))
        ink = (27, 61, 94)
        draw_center("CLOUD SHOP", 49, big_font, ink)
        draw_center(f"YOUR COINS: {self.money}    |    TAB: CHANGE PAGE", 109, font, (156, 103, 15))
        if self.shop_tab == "cosmetics":
            draw_center("CHARACTER COSMETICS", 146, medium_font, ink)
            entries = [
                ("1", "cap", "RED CAP", "Red baseball cap"),
                ("2", "crown", "GOLD CROWN", "Shiny royal crown"),
                ("3", "halo", "SKY HALO", "Glowing halo"),
            ]
            for i, (key, item, name, detail) in enumerate(entries):
                y = 172 + i * 100
                pygame.draw.rect(screen, (224, 240, 253), (85, y, 630, 90), border_radius=14)
                status = ("EQUIPPED" if self.equipped_cosmetic == item else
                          "OWNED - EQUIP" if item in self.cosmetics else f"{SHOP_PRICES[item]} COINS")
                draw_center(f"[{key}] {name}  |  {status}", y+28, font, ink)
                draw_center(detail, y+62, small_font, (68, 102, 132))
        else:
            draw_center("DISASTER COUNTER EQUIPMENT", 142, medium_font, ink)
            for i, (item, data) in enumerate(COUNTER_ITEMS.items()):
                label, disaster, cost, effect = data
                y = 157 + i * 43
                pygame.draw.rect(screen, (226, 242, 250) if i % 2 == 0 else
                                 (241, 248, 253), (78, y, 644, 40), border_radius=10)
                owned = "READY (1 USE)" if item in self.counter_items else f"{cost} COINS"
                line = f"[{i+1}] {label}   {owned}"
                draw_center(line, y+11, small_font, ink)
                draw_center(effect, y+30, small_font, (66, 103, 127))
        if self.shop_message:
            draw_center(self.shop_message, 518, small_font, (98, 69, 164))
        draw_center("1-8: buy equipment    TAB: cosmetics    B / Esc: close", 565,
                    small_font, ink)

    def draw_inventory(self):
        """Toggleable, right-side inventory. I shows/hides it during gameplay."""
        if not self.inventory_open:
            return
        labels = {key: data[0] for key, data in COUNTER_ITEMS.items()}
        ready = [labels[key] for key in COUNTER_ITEMS if key in self.counter_items]
        active = [labels[key] for key, event in (
            ("umbrella", "meteor"), ("boat", "rain"), ("rod", "lightning"),
            ("rod", "charged"), ("coat", "snow"), ("shoes", "wind"),
            ("binoculars", "fog")) if event in self.counter_effects]
        lines = [f"{name}  - READY" for name in ready]
        lines += [f"{name}  - ACTIVE" for name in dict.fromkeys(active)]
        if self.guard_bird:
            lines.append("Pet bird  - GUARDING")
        if self.bird_battle:
            lines.append("Pet bird  - FIGHTING")
        if self.magnet_time > 0:
            lines.append(f"Magnet  - {self.magnet_time:.0f}s")
        if not lines:
            lines = ["No gear yet"]

        x, y, w = WIDTH - 239, 135, 229
        h = min(390, max(72, 47 + 27 * len(lines)))
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((255, 255, 255, 231))
        screen.blit(panel, (x, y))
        pygame.draw.rect(screen, (91, 145, 190), (x, y, w, h), 2, border_radius=10)
        title = small_font.render("INVENTORY  [I] HIDE", True, (30, 72, 112))
        screen.blit(title, (x + 12, y + 12))
        for i, label in enumerate(lines[:12]):
            text = pygame.font.SysFont("Arial", 15).render(label, True, (34, 78, 108))
            screen.blit(text, (x + 12, y + 42 + i * 27))

    def draw_binocular_view(self):
        """Follow the player with two clear lenses when binocular fog protection is active."""
        if not (self.weather_active("fog") and "fog" in self.counter_effects):
            return
        cx = WIDTH // 2
        cy = HEIGHT // 2
        # The world stays clear inside the lenses. Everything else is darkened.
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((18, 36, 51, 227))
        radius = 184
        for offset in (-133, 133):
            pygame.draw.circle(veil, (0, 0, 0, 0), (cx + offset, cy), radius)
        screen.blit(veil, (0, 0))
        for offset in (-133, 133):
            pygame.draw.circle(screen, (25, 52, 64), (cx + offset, cy), radius, 9)
            pygame.draw.circle(screen, (171, 210, 229), (cx + offset, cy), radius - 7, 2)
        pygame.draw.rect(screen, (25, 52, 64), (cx - 53, cy - 25, 106, 50), border_radius=8)
        # The camera view moves with the character, without interfering with controls.

    def draw_cosmetic(self):
        item = self.equipped_cosmetic
        if item is None:
            return
        x = round(self.player.x)
        y = round(self.player.y - self.camera_y)
        cx = x + PLAYER_SIZE[0] // 2
        if item == "cap":
            pygame.draw.ellipse(screen, (202, 42, 55), (cx - 17, y - 5, 34, 15))
            pygame.draw.rect(screen, (239, 65, 77), (cx - 16, y - 8, 30, 9), border_radius=4)
            pygame.draw.ellipse(screen, (165, 25, 42), (cx + 6, y + 1, 20, 6))
        elif item == "crown":
            pygame.draw.polygon(screen, (255, 206, 55), [
                (cx - 17, y + 7), (cx - 17, y - 11), (cx - 9, y - 4),
                (cx, y - 18), (cx + 9, y - 4), (cx + 17, y - 11), (cx + 17, y + 7)])
            pygame.draw.rect(screen, (229, 155, 28), (cx - 17, y + 3, 34, 6))
            pygame.draw.circle(screen, (89, 179, 255), (cx, y), 4)
        elif item == "halo":
            pygame.draw.ellipse(screen, (255, 228, 105), (cx - 21, y - 19, 42, 13), 5)
            pygame.draw.ellipse(screen, WHITE, (cx - 16, y - 16, 32, 7), 2)

    def weather_active(self, name):
        return name in self.active_weather

    def finish_weather(self, kind):
        """End only this disaster; any other active one keeps running."""
        self.active_weather.pop(kind, None)
        self.counter_effects.discard(kind)
        if kind == "wind":
            self.wind_protected = False
        if kind == "rain":
            self.flood_height = 0.0
            self.flood_protected = False
        elif kind == "snow":
            self.snow_protected = False
        elif kind == "meteor":
            self.meteor_protected = False
            self.meteor_warning = 0.0
            self.meteor_shower_time = 0.0
            self.meteor_spawn_timer = 0.0
            self.meteors.clear()
        elif kind == "lightning":
            self.lightning_warning = 0.0
            self.lightning_strike = 0.0
            self.lightning_hit = False
        elif kind == "fog":
            self.fog_time = 0.0
            self.fog_protected = False
        # Wind has no lingering effects once its timer expires.

    def update_weather(self, dt):
        """Schedule at most one disaster at a time, with a break between events."""
        if not self.active_weather:
            self.weather_timer -= dt
            if self.weather_timer <= 0:
                choices = [name for name in ("rain", "snow", "meteor", "lightning", "fog", "wind")
                           if name != self.last_weather]
                kind = random.choice(choices)
                self.last_weather = kind
                self.active_weather[kind] = 0.0
                # Next break starts after the disaster finishes.
                self.weather_timer = random.uniform(*WEATHER_BREAK_INTERVAL)
                if kind == "meteor":
                    self.meteor_warning = METEOR_WARNING_DURATION
                    self.meteor_shower_time = 0.0
                    self.meteor_spawn_timer = 0.0
                    self.meteors.clear()
                elif kind == "lightning":
                    self.lightning_warning = LIGHTNING_WARNING_DURATION
                    self.lightning_strike = 0.0
                    self.lightning_hit = False
                    self.lightning_x = max(38, min(WIDTH - 38,
                        self.player.rect.centerx + random.randint(-55, 55)))
                elif kind == "fog":
                    self.fog_time = FOG_DURATION
                    self.fog_protected = False

        for kind in list(self.active_weather):
            self.active_weather[kind] += dt
            elapsed = self.active_weather[kind]
            if kind == "rain":
                progress = min(1.0, elapsed / RAIN_DURATION)
                self.flood_height = RAIN_MAX_FLOOD_HEIGHT * progress
                for i, (x, y, speed) in enumerate(self.rain_drops):
                    self.rain_drops[i] = ((x - speed * .23 * dt) % WIDTH,
                                          (y + speed * dt) % HEIGHT, speed)
                if elapsed >= RAIN_DURATION:
                    self.finish_weather(kind)
            elif kind == "snow":
                for i, (x, y, speed, phase) in enumerate(self.snow_flakes):
                    self.snow_flakes[i] = (
                        (x + math.sin(self.elapsed * 1.3 + phase) * 12 * dt) % WIDTH,
                        (y + speed * dt) % HEIGHT, speed, phase
                    )
                if elapsed >= SNOW_DURATION:
                    self.finish_weather(kind)
            elif kind == "meteor":
                if self.meteor_warning > 0:
                    self.meteor_warning = max(0.0, self.meteor_warning - dt)
                    if self.meteor_warning == 0:
                        self.meteor_shower_time = METEOR_SHOWER_DURATION
                        self.meteor_spawn_timer = 0.12
                else:
                    self.meteor_shower_time = max(0.0, self.meteor_shower_time - dt)
                    self.meteor_spawn_timer -= dt
                    if self.meteor_spawn_timer <= 0:
                        self.meteors.append(Meteor(self.camera_y))
                        self.meteor_spawn_timer = random.uniform(*METEOR_SPAWN_INTERVAL)
                    if self.meteor_shower_time <= 0:
                        self.finish_weather(kind)
            elif kind == "lightning":
                if self.lightning_warning > 0:
                    self.lightning_warning = max(0.0, self.lightning_warning - dt)
                    if self.lightning_warning == 0:
                        self.lightning_strike = LIGHTNING_STRIKE_DURATION
                elif self.lightning_strike > 0:
                    self.lightning_strike = max(0.0, self.lightning_strike - dt)
                    if self.lightning_strike == 0:
                        self.finish_weather(kind)
            elif kind == "fog":
                self.fog_time = max(0.0, self.fog_time - dt)
                if self.fog_time == 0:
                    self.finish_weather(kind)
            elif kind == "wind":
                if elapsed >= WIND_DURATION:
                    self.finish_weather(kind)

    def draw_weather(self):
        """Draw the currently active weather event."""
        if self.weather_active("rain"):
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((30, 65, 115, 40))
            screen.blit(veil, (0, 0))
            for x, y, speed in self.rain_drops:
                px, py = int(x), int(y)
                pygame.draw.line(screen, (184, 220, 255), (px, py),
                                 (px - 7, py + 17), 2)
            water_top = HEIGHT - round(self.flood_height)
            if water_top < HEIGHT:
                water = pygame.Surface((WIDTH, HEIGHT - water_top), pygame.SRCALPHA)
                water.fill((29, 114, 209, 200))
                screen.blit(water, (0, water_top))
                pts = [(x, water_top + round(5 * math.sin(x * .045 + self.elapsed * 5)))
                       for x in range(0, WIDTH + 1, 8)]
                pygame.draw.lines(screen, (198, 237, 255), False, pts, 3)

        if self.weather_active("snow"):
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((202, 226, 251, 70))
            screen.blit(veil, (0, 0))
            for cloud in self.clouds:
                if cloud.removed:
                    continue
                cy = round(cloud.y - self.camera_y)
                if -20 < cy < HEIGHT + 20:
                    pygame.draw.line(screen, (220, 247, 255),
                                     (cloud.rect.left + 6, cy - 2),
                                     (cloud.rect.right - 6, cy - 2), 4)
            for x, y, speed, phase in self.snow_flakes:
                pygame.draw.circle(screen, WHITE, (int(x), int(y)), 2)

        # Moving streaks show that the wind is blowing from right to left.
        if self.weather_active("wind"):
            for i in range(22):
                y = 75 + (i * 41) % (HEIGHT - 105)
                x = round((i * 101 - self.elapsed * 150) % (WIDTH + 110))
                pygame.draw.line(screen, (198, 225, 245), (x, y),
                                 (x - 40 - (i % 3) * 10, y), 2)

        # Keep the weather status labels readable.
        lines = []
        if self.weather_active("rain"):
            lines.append(f"FLOOD RISING: {max(0, RAIN_DURATION - self.active_weather['rain']):.0f}s")
        if self.weather_active("snow"):
            label = "SNOW: SHIELDED" if self.snow_protected else "SNOW: PLAYER SLOWED"
            lines.append(f"{label}: {max(0, SNOW_DURATION - self.active_weather['snow']):.0f}s")
        if self.meteor_warning > 0:
            lines.append(f"METEOR SHOWER IN: {self.meteor_warning:.1f}s")
        elif self.meteor_shower_time > 0:
            lines.append(f"METEOR SHOWER: {self.meteor_shower_time:.1f}s")
        if self.lightning_warning > 0:
            lines.append(f"LIGHTNING WARNING: {self.lightning_warning:.1f}s")
        if self.weather_active("fog"):
            lines.append(f"FOG: {self.fog_time:.1f}s")
        if self.weather_active("wind"):
            remaining = max(0, WIND_DURATION - self.active_weather["wind"])
            lines.append(f"WIND FROM RIGHT: {remaining:.1f}s")
        for i, label in enumerate(lines):
            draw_center(label, 148 + i * 32, small_font, (26, 57, 97))

    def update_charged_clouds(self, dt, previous_ground):
        """Arm charged clouds when the player lands on their lower target."""
        landed = self.player.grounded_on
        for cloud in self.clouds:
            if cloud.kind != "charged" or cloud.target_cloud is None:
                continue
            target = cloud.target_cloud
            if target not in self.clouds:
                cloud.charge_state = "done"
                continue
            if (cloud.charge_state == "ready"
                    and landed is target and landed is not previous_ground):
                cloud.charge_state = "warning"
                cloud.charge_timer = CHARGED_WARNING_DURATION
                self.player.boost_text = "CHARGED CLOUD! MOVE OR JUMP!"
                self.player.boost_message_time = 1.5
            elif cloud.charge_state == "warning":
                cloud.charge_timer -= dt
                if cloud.charge_timer <= 0:
                    cloud.charge_state = "striking"
                    cloud.charge_timer = CHARGED_STRIKE_DURATION
            elif cloud.charge_state == "striking":
                # The electrical discharge hits the TARGET CLOUD, not the
                # entire screen. A player safely above or off it is unharmed.
                if not cloud.charge_hit and not self.game_over:
                    near_target = (self.player.rect.right > target.rect.left - 5
                                   and self.player.rect.left < target.rect.right + 5
                                   and target.rect.top - 34 <= self.player.rect.bottom
                                   <= target.rect.bottom + 32)
                    if self.player.grounded_on is target or near_target:
                        cloud.charge_hit = True
                        if "charged" not in self.counter_effects:
                            self.game_over = True
                            self.game_over_reason = "STRUCK BY A CHARGED CLOUD!"
                cloud.charge_timer -= dt
                if cloud.charge_timer <= 0:
                    cloud.charge_state = "done"
                    self.counter_effects.discard("charged")

    def draw_counter_effects(self):
        """Player-centered visuals for consumed protective gear (no external assets)."""
        cx = self.player.rect.centerx
        feet = round(self.player.rect.bottom - self.camera_y)
        top = round(self.player.rect.top - self.camera_y)
        t = self.elapsed
        if "rain" in self.counter_effects and self.weather_active("rain"):
            # The boat appears ONLY when the character actually touches floodwater.
            waterline = HEIGHT - self.flood_height
            cy = min(feet + 6, round(waterline + 2))
            pygame.draw.polygon(screen, (129, 75, 40),
                               [(cx-37,cy-7),(cx+37,cy-7),(cx+25,cy+13),(cx-26,cy+13)])
            pygame.draw.line(screen,(255,245,218),(cx,cy-45),(cx,cy-6),3)
            pygame.draw.polygon(screen,(252,248,219),[(cx,cy-43),(cx,cy-10),(cx+24,cy-10)])
            pygame.draw.arc(screen,(237,250,255),(cx-48,cy+2,96,20),0,math.pi,3)
        if "meteor" in self.counter_effects and self.weather_active("meteor"):
            # An umbrella canopy unfolds over the player for this shower.
            pygame.draw.arc(screen, (67, 157, 233),(cx-41,top-35,82,54),0,math.pi,8)
            pygame.draw.line(screen,(40,83,135),(cx,top-9),(cx,feet),3)
            pygame.draw.arc(screen,(40,83,135),(cx,feet-14,15,17),math.pi,2*math.pi,3)
        if "snow" in self.counter_effects and self.weather_active("snow"):
            # Jacket sleeves and torso appear over the character.
            pygame.draw.rect(screen,(58,142,213),(cx-16,top+24,32,25),border_radius=7)
            pygame.draw.line(screen,(228,245,255),(cx,top+25),(cx,top+46),3)
            pygame.draw.line(screen,(58,142,213),(cx-13,top+26),(cx-25,top+40),8)
            pygame.draw.line(screen,(58,142,213),(cx+13,top+26),(cx+25,top+40),8)
        if "wind" in self.counter_effects and self.weather_active("wind"):
            for dx in (-13,13):
                pygame.draw.ellipse(screen,(140,78,207),(cx+dx-12,feet-7,24,12))
                pygame.draw.line(screen,(176,130,231),(cx+dx-14,feet+6),(cx+dx+14,feet+6),3)
        if "fog" in self.counter_effects and self.weather_active("fog"):
            # Oversized binocular lenses attached to the character's face.
            for dx in (-15, 15):
                pygame.draw.circle(screen, (33, 82, 69), (cx + dx, top + 17), 17)
                pygame.draw.circle(screen, (132, 212, 207), (cx + dx, top + 17), 12)
                pygame.draw.circle(screen, (221, 250, 247), (cx + dx - 4, top + 12), 4)
            pygame.draw.line(screen, (34, 87, 73), (cx - 3, top + 17), (cx + 3, top + 17), 6)
        if ("lightning" in self.counter_effects or "charged" in self.counter_effects):
            # Lightning rod held up with an electrical deflection halo.
            pygame.draw.line(screen,(88,101,126),(cx+22,top-36),(cx+22,top+28),5)
            pygame.draw.circle(screen,(255,219,89),(cx+22,top-37),5)
            if self.effect_flash > 0:
                pygame.draw.circle(screen,(255,224,109),(cx+22,top-37),24,3)
        if self.racket_swing_time > 0:
            d = self.racket_swing_direction
            fx, fy = cx + 30*d, top + 8
            pygame.draw.line(screen, (120, 65, 150), (cx+10*d, top+25), (fx, fy), 7)
            pygame.draw.ellipse(screen, (193, 83, 157), (fx-20, fy-28, 40, 43), 5)
            for dy in (-14,-5,4):
                pygame.draw.line(screen, (236, 217, 249), (fx-15, fy+dy), (fx+15, fy+dy), 1)
            pygame.draw.arc(screen, (255, 229, 90), (fx-35, fy-35, 70, 70), 0, math.pi, 4)
        if self.guard_bird:
            bx, by = cx + 55, top - 5 + round(5*math.sin(t*9))
            pygame.draw.ellipse(screen, (58, 154, 119), (bx-19,by-11,38,24))
            pygame.draw.polygon(screen, (81, 195, 153), [(bx-5,by), (bx-29,by-19), (bx-17,by+9)])
            pygame.draw.polygon(screen, (242, 195, 72), [(bx+15,by-3),(bx+26,by+1),(bx+15,by+6)])
            pygame.draw.circle(screen, WHITE, (bx+9,by-5), 3)
        if self.effect_flash > 0:
            opacity = int(110 * min(1.0,self.effect_flash))
            halo = pygame.Surface((100,110),pygame.SRCALPHA)
            pygame.draw.circle(halo,(119,240,218,opacity),(50,55),48,3)
            screen.blit(halo,(cx-50,top-29))

    def draw_bird_battle(self):
        """Visible dogfight: both birds circle, flap, collide and leave sparkles."""
        battle = self.bird_battle
        if not battle:
            return
        progress = 1 - battle["time"] / 1.55
        cx = round(battle["x"])
        cy = round(battle["y"] - self.camera_y)
        if not (-90 < cy < HEIGHT + 90):
            return
        phase = progress * math.tau * 4
        radius = 32 * (1 - progress * 0.55)
        positions = [
            (cx + round(math.cos(phase) * radius), cy + round(math.sin(phase) * 18)),
            (cx - round(math.cos(phase) * radius), cy - round(math.sin(phase) * 18)),
        ]
        for i, (bx, by) in enumerate(positions):
            color = (55, 183, 118) if i == 0 else (83, 90, 143)
            wing = round(15 * math.sin(self.elapsed * 25 + i))
            pygame.draw.ellipse(screen, color, (bx-17, by-10, 34, 22))
            pygame.draw.polygon(screen, color,
                [(bx-3, by), (bx-31, by-14+wing), (bx-16, by+9)])
            pygame.draw.polygon(screen, color,
                [(bx+3, by), (bx+31, by-14+wing), (bx+16, by+9)])
            pygame.draw.polygon(screen, (255, 191, 62),
                [(bx+17, by-3), (bx+28, by), (bx+17, by+4)])
            pygame.draw.circle(screen, WHITE, (bx+8, by-4), 3)
        for j in range(7):
            a = phase + j * (math.tau / 7)
            px = cx + round(math.cos(a) * (18 + 14 * progress))
            py = cy + round(math.sin(a) * (17 + 10 * progress))
            pygame.draw.circle(screen, (255, 207, 72), (px,py), 2 + (j%2))
        message = small_font.render("PET BIRD VS ENEMY!", True, (39, 112, 80))
        screen.blit(message, message.get_rect(center=(cx, cy - 54)))

    def draw_charged_clouds(self):
        """Warn clearly, then animate a bolt between charged and target clouds."""
        for cloud in self.clouds:
            if cloud.kind != "charged" or cloud.target_cloud is None:
                continue
            if cloud.charge_state not in ("warning", "striking"):
                continue
            target = cloud.target_cloud
            x1 = cloud.rect.centerx
            y1 = round(cloud.rect.bottom - self.camera_y + 2)
            x2 = target.rect.centerx
            y2 = round(target.rect.top - self.camera_y - 5)
            if y2 < -100 or y1 > HEIGHT + 100:
                continue
            # Red pulsing outline highlights the exact platform in danger.
            pulse = 3 + int(2 * abs(math.sin(self.elapsed * 10)))
            target_box = target.rect.move(0, -round(self.camera_y))
            pygame.draw.rect(screen, (240, 74, 78), target_box.inflate(12, 12), pulse, border_radius=9)
            if cloud.charge_state == "warning":
                pygame.draw.line(screen, (241, 103, 103), (x1, y1), (x2, y2), 2)
                remaining = max(0, cloud.charge_timer)
                label = small_font.render(f"MOVE! {remaining:.1f}s", True, (150, 31, 58))
                screen.blit(label, label.get_rect(center=(x2, y2 - 35)))
            else:
                bends = [(x1, y1)]
                for i in range(1, 6):
                    fraction = i / 6
                    bends.append((round(x1 + (x2 - x1) * fraction
                                        + (10 if i % 2 else -12)),
                                  round(y1 + (y2 - y1) * fraction)))
                bends.append((x2, y2))
                pygame.draw.lines(screen, (135, 65, 220), False, bends, 12)
                pygame.draw.lines(screen, (255, 245, 173), False, bends, 5)

    def update(self, dt: float, jump: bool):
        if self.paused or self.game_over:
            return
        self.elapsed += dt
        self.effect_flash = max(0.0, self.effect_flash - dt)
        self.racket_swing_time = max(0.0, self.racket_swing_time - dt)
        self.magnet_time = max(0, self.magnet_time - dt)
        self.update_weather(dt)

        # Snow slows the PLAYER only. Moving clouds retain their normal speed.
        for cloud in self.clouds:
            cloud.update(dt)
        previous_ground = self.player.grounded_on
        snow_slow = (self.weather_active("snow") and not self.snow_protected)
        self.player.update(dt, self.clouds, jump,
                           speed_multiplier=SNOW_MOVE_MULTIPLIER if snow_slow else 1.0,
                           wind_speed=-WIND_PUSH_SPEED if self.weather_active("wind") and not self.wind_protected else 0.0)

        # Pick up coins only once; a magnet extends the pickup radius.
        reach = 105 if self.magnet_time > 0 else 24
        player_cx, player_cy = self.player.rect.center
        for coin in self.coins:
            if coin.collected or coin.cloud.removed:
                continue
            cx, cy = coin.center(self.elapsed)
            if abs(cx - player_cx) < reach + PLAYER_SIZE[0] // 2 and abs(cy - player_cy) < reach:
                coin.collected = True
                self.money += 1

        # Award height points only when a NEW maximum height is reached.
        # Keep score separate from height, so hazard deductions are permanent.
        current_height = max(0, int(self.start_bottom - self.player.rect.bottom))
        if current_height > self.best_height:
            self.score += current_height - self.best_height
            self.best_height = current_height

        # Birds cross the visible play area and push the player off clouds.
        self.hit_cooldown = max(0.0, self.hit_cooldown - dt)
        self.bird_timer -= dt
        if self.bird_timer <= 0:
            self.birds.append(BirdObstacle(self.camera_y + random.randint(110, HEIGHT - 110)))
            self.bird_timer = random.uniform(5.5, 9.5)
        if self.bird_battle is not None:
            self.bird_battle["time"] -= dt
            if self.bird_battle["time"] <= 0:
                self.bird_battle = None
        for bird in self.birds:
            bird.update(dt, self.elapsed)
            if (self.guard_bird and self.bird_battle is None
                    and abs(bird.rect.centerx - self.player.rect.centerx) < 105
                    and abs(bird.rect.centery - self.player.rect.centery) < 90):
                # Save world position so the fight is visible while scrolling.
                self.bird_battle = {
                    "x": float(bird.rect.centerx), "y": float(bird.rect.centery),
                    "time": 1.55,
                }
                bird.hit = True
                self.guard_bird = False
                self.player.boost_text = "PET BIRD IS FIGHTING THE ENEMY!"
                self.player.boost_message_time = 1.6
                continue
            if self.hit_cooldown <= 0 and self.player.rect.colliderect(bird.rect):
                self.player.hit_by_bird(bird.direction)
                self.hit_cooldown = 1.4
        self.birds = [bird for bird in self.birds if not bird.hit and not bird.gone()
                      and bird.y < self.camera_y + HEIGHT + 100]

        # Plane collisions subtract directly from the running score.
        # Each aircraft can penalize only once.
        self.plane_timer -= dt
        if self.plane_timer <= 0:
            self.planes.append(PlaneObstacle(
                self.camera_y + random.randint(100, HEIGHT - 130)))
            self.plane_timer = random.uniform(*PLANE_SPAWN_INTERVAL)
        for plane in self.planes:
            plane.update(dt)
            if not plane.hit and self.player.rect.colliderect(plane.rect):
                plane.hit = True
                points_lost = min(self.score, PLANE_SCORE_PENALTY)
                self.score -= points_lost
                self.player.boost_text = f"PLANE HIT: -{points_lost} POINTS!"
                self.player.boost_message_time = 1.7
        self.planes = [p for p in self.planes if not p.gone()
                       and p.y < self.camera_y + HEIGHT + 110]

        # Shooting stars instantly end a run on direct contact.
        self.star_timer -= dt
        if self.star_timer <= 0:
            self.stars.append(ShootingStar(self.camera_y))
            self.star_timer = random.uniform(*STAR_SPAWN_INTERVAL)
        for star in self.stars:
            star.update(dt)
            if getattr(star, "deflected", False) or self.game_over:
                continue
            # Automatic racket fires when a star approaches the player's hitbox.
            danger_zone = self.player.rect.inflate(72, 66)
            if "racket" in self.counter_items and danger_zone.colliderect(star.rect):
                self.counter_items.remove("racket")
                self.racket_swing_time = 0.75
                self.racket_swing_direction = (1 if star.rect.centerx >= self.player.rect.centerx else -1)
                star.deflected = True
                star.vx = self.racket_swing_direction * 740.0
                star.vy = -500.0
                self.effect_flash = 0.75
                self.player.boost_text = "AUTO SMASH! STAR DEFLECTED!"
                self.player.boost_message_time = 1.6
                continue
            if self.player.rect.colliderect(star.rect):
                self.game_over = True
                self.game_over_reason = "HIT BY A SHOOTING STAR!"
                break
        self.stars = [s for s in self.stars if not s.gone(self.camera_y)]

        # Meteor collisions are checked only during the meteor event.
        for meteor in self.meteors:
            meteor.update(dt)
            if not self.game_over and self.player.rect.colliderect(meteor.rect):
                if self.meteor_protected:
                    meteor.x = -9999  # Block meteors for the rest of this shower.
                    meteor.update_hitbox()
                else:
                    self.game_over = True
                    self.game_over_reason = "HIT BY A METEOR!"
        self.meteors = [m for m in self.meteors if not m.gone(self.camera_y)]

        # The lightning bolt occupies one clearly marked horizontal lane.
        # The entire vertical lane is dangerous only during the visible strike.
        if (not self.game_over and self.lightning_strike > 0
                and not self.lightning_hit):
            lane = pygame.Rect(self.lightning_x - LIGHTNING_STRIKE_WIDTH // 2,
                               0, LIGHTNING_STRIKE_WIDTH, HEIGHT)
            player_screen = self.player.rect.move(0, -round(self.camera_y))
            if lane.colliderect(player_screen):
                self.lightning_hit = True
                if "lightning" not in self.counter_effects:
                    self.game_over = True
                    self.game_over_reason = "STRUCK BY LIGHTNING!"

        # Collect the power-up when landing on its cloud, not by
        # brushing against a floating item while jumping past it.
        landed_cloud = self.player.grounded_on
        if not self.game_over and landed_cloud is not None and landed_cloud is not previous_ground:
            item = self.powerups_by_cloud.get(landed_cloud)
            if item is not None and not item.used:
                item.used = True
                if item.kind == "magnet":
                    self.magnet_time = 15.0
                    self.player.boost_text = "COIN MAGNET: 15 SECONDS!"
                    self.player.boost_message_time = 1.5
                elif item.kind in COUNTER_ITEMS:
                    self.counter_items.add(item.kind)
                    self.player.boost_text = f"PICKED UP {COUNTER_ITEMS[item.kind][0].upper()} (1 USE)!"
                    self.player.boost_message_time = 1.8
                else:
                    self.player.boost(item.kind)

        # Charged clouds activate after landing on their platform below.
        self.update_charged_clouds(dt, previous_ground)

        # Camera moves up toward player smoothly and never scrolls back down.
        target = self.player.y - HEIGHT * 0.34
        if target < self.camera_y:
            smoothing = 1 - math.exp(-13 * dt)
            self.camera_y += (target - self.camera_y) * smoothing

        # Floodwater occupies the bottom of the CAMERA viewport.
        # Touching it ends the run, even if the player is on a low cloud.
        if (not self.game_over and self.weather_active("rain")
                and not self.flood_protected
                and self.player.rect.bottom - self.camera_y >= HEIGHT - self.flood_height):
            self.game_over = True
            self.game_over_reason = "YOU DROWNED IN THE FLOOD!"

        # When the boat is deployed, float just above the rising waterline.
        # Keep the character inside the playable area and away from drowning.
        if (not self.game_over and self.weather_active("rain")
                and "rain" in self.counter_effects):
            water_top_world = self.camera_y + HEIGHT - self.flood_height
            safe_y = water_top_world - PLAYER_SIZE[1] - 6
            if self.player.y > safe_y:
                self.player.y = safe_y
                self.player.vy = min(0.0, self.player.vy)
                self.player.grounded_on = None
                self.player.rect.topleft = (round(self.player.x), round(self.player.y))

        self.generate_clouds()
        self.coins = [c for c in self.coins if not c.collected
                      and c.cloud.y < self.camera_y + HEIGHT + 170]
        self.boosters = [b for b in self.boosters if not b.used
                         and b.cloud.y < self.camera_y + HEIGHT + 170]
        self.powerups_by_cloud = {b.cloud: b for b in self.boosters}
        # Temporarily invisible storm clouds must remain in the world
        # so their respawn timers keep counting down.
        self.clouds = [c for c in self.clouds
                       if c.y < self.camera_y + HEIGHT + 170]
        if self.player.grounded_on not in self.clouds:
            self.player.grounded_on = None
        if not self.game_over and self.player.y - self.camera_y > HEIGHT + 15:
            self.game_over = True
            self.game_over_reason = "YOU FELL!"

    def draw(self):
        self.sky.draw(screen, self.camera_y, self.score, self.elapsed)
        for cloud in self.clouds:
            cloud.draw(screen, self.camera_y)
        for item in self.boosters:
            item.draw(screen, self.camera_y, self.elapsed)
        for coin in self.coins:
            coin.draw(screen, self.camera_y, self.elapsed)
        for bird in self.birds:
            bird.draw(screen, self.camera_y, self.elapsed)
        for plane in self.planes:
            plane.draw(screen, self.camera_y)
        for star in self.stars:
            star.draw(screen, self.camera_y)
        for meteor in self.meteors:
            meteor.draw(screen, self.camera_y, self.elapsed)
        self.player.draw(screen, self.camera_y)
        self.draw_cosmetic()
        self.draw_weather()
        self.draw_charged_clouds()
        self.draw_counter_effects()
        self.draw_bird_battle()


        score_text = font.render(
            f"Score: {self.score}",
            True, (20, 52, 79))
        screen.blit(score_text, (20, 16))
        money_text = font.render(f"COINS: {self.money}", True, (160, 98, 10))
        screen.blit(money_text, (20, 48))
        if self.player.boost_message_time > 0:
            draw_center(self.player.boost_text, 70, small_font, (18, 53, 92))

        # Fog obscures the playfield without slowing the game.
        if self.weather_active("fog") and not self.fog_protected:
            fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fog.fill((230, 236, 243, FOG_OPACITY))
            screen.blit(fog, (0, 0))
            draw_center(f"DENSE FOG  {self.fog_time:.1f}s", 105, font, (48, 64, 78))
        elif self.weather_active("fog"):
            draw_center("FOG PROTECTION ACTIVE", 105, small_font, (38, 95, 115))

        # Lightning uses a warning lane, then a single visible strike.
        if self.weather_active("lightning"):
            x = int(self.lightning_x)
            if self.lightning_warning > 0:
                warning = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                alpha = 70 + int(45 * (1 + math.sin(self.elapsed * 15)))
                pygame.draw.rect(warning, (255, 73, 50, alpha),
                                 (x - LIGHTNING_STRIKE_WIDTH // 2, 0,
                                  LIGHTNING_STRIKE_WIDTH, HEIGHT))
                screen.blit(warning, (0, 0))
                pygame.draw.line(screen, (237, 62, 53), (x, 0), (x, HEIGHT), 3)
                draw_center(f"LIGHTNING! DODGE THE RED LANE  {self.lightning_warning:.1f}s",
                            160, small_font, (169, 34, 33))
            elif self.lightning_strike > 0:
                glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                pygame.draw.rect(glow, (255, 239, 131, 90),
                                 (x - 38, 0, 76, HEIGHT))
                screen.blit(glow, (0, 0))
                # Zigzag center line, confined to the marked strike lane.
                pts = [(x, 0)]
                for y in range(30, HEIGHT, 30):
                    pts.append((x + (10 if (y // 30) % 2 else -10), y))
                pts.append((x, HEIGHT))
                pygame.draw.lines(screen, (251, 202, 69), False, pts, 19)
                pygame.draw.lines(screen, WHITE, False, pts, 8)

        self.draw_binocular_view()
        self.draw_inventory()

        if self.paused or self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((14, 32, 65, 100))
            screen.blit(overlay, (0, 0))
            title = "GAME OVER" if self.game_over else "PAUSED"
            label = big_font.render(title, True, (255, 255, 255))
            screen.blit(label, label.get_rect(center=(WIDTH // 2, 255)))
            info = font.render(
                "R: replay   M: menu   N: switch player" if self.game_over else "Esc: resume   M: menu   N: switch player",
                True, (255, 255, 255),
            )
            screen.blit(info, info.get_rect(center=(WIDTH // 2, 325)))
            if self.game_over:
                draw_center(f"Final score: {self.score}", 380, font)
                if self.game_over_reason:
                    draw_center(self.game_over_reason, 417, small_font)
                if self.save_error:
                    draw_center("Score could not be saved!", 425, small_font, (255, 215, 125))
