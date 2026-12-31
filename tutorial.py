"""Tutorial pages and menu artwork."""
from __future__ import annotations
from shared import *

TUTORIAL_PAGES = [
    ("MULTIPLAYER", "Two-player cloud race", [
        "P1: A/D move, W jump, F punch, Q shoot.",
        "P2: Arrows move, Up jump, Right Shift punch, / shoot.",
        "K toggles punching. R restarts; M returns to mode menu.",
        "Falling below the shared camera eliminates that player.",
        "More clouds create multiple upward routes.",
    ], "controls"),
    ("MULTIPLAYER", "Combat and survival", [
        "F or Right Shift always animates a punch, even when it misses.",
        "A close same-cloud punch knocks your opponent sideways with a hop.",
        "Punches have a 1.45-second cooldown.",
        "Rare blasters give 3 shots; bulletproof vests block 1 hit.",
        "Blaster hits eliminate players without a vest.",
        "Counter gear helps against natural disasters automatically.",
        "No gray clouds or shopping during multiplayer.",
        "C opens CLOUD SHOP only in Endless mode.",
    ], "controls"),
    ("COMBAT", "Blaster and bulletproof vest", [
        "The blaster and vest are both multiplayer-only pickups.",
        "Blaster: 1.4% spawn chance per cloud; 3 shots per pickup.",
        "Bulletproof vest: 0.8% chance; blocks one incoming shot.",
        "Player 1 fires with Q; Player 2 with / or Right Ctrl.",
        "A hit eliminates an opponent without a vest.",
        "Punch animation always plays; stronger shoves have a cooldown.",
    ], "combat"),
    ("WELCOME", "Your mission", [
        "Jump from cloud to cloud and climb as high as you can.",
        "Each new height earns score points for the leaderboard.",
        "Collect coins along the way and customize your character.",
    ], "welcome"),
    ("CONTROLS", "Move and jump", [
        "A / D or Left / Right arrows: move horizontally.",
        "Space, W, or Up arrow: jump when on a cloud.",
        "C: Shop. TAB in shop: switch page. 1-8: purchase.",
        "G: manual gear (racket activates automatically). I: show/hide inventory.",
        "T: tutorial. Esc: pause.",
        "L: leaderboard. R: restart. M: mode menu. N: switch player.",
    ], "controls"),
    ("CONTROLS", "Menus and keyboard shortcuts", [
        "L: open leaderboard. C: request score reset.",
        "Y: confirm leaderboard reset. N: cancel or switch players.",
        "T: tutorial. Left/Right or A/D: change tutorial page.",
        "Enter: select, start, or advance. Esc: back or pause.",
        "I: open/close the right-side inventory while playing.",
        "C: open or close shop. TAB changes shop pages; 1-8 purchases.",
    ], "controls"),
    ("CLOUDS", "Four platform types", [
        "White clouds stay in place; blue clouds move sideways.",
        "Gray clouds disappear after landing, then return.",
        "Purple charged clouds threaten the cloud directly below them.",
    ], "clouds"),
    ("CLOUDS", "Charged purple cloud", [
        "A charged cloud appears above another cloud platform.",
        "Landing on the lower platform starts a 2.5-second warning.",
        "Move away or jump onto the purple cloud before the strike.",
        "A lightning rod blocks charged-cloud hits.",
    ], "charged"),
    ("POWER-UP", "Rocket", [
        "Land on a cloud with a rocket to launch far upward.",
        "Rockets are consumed after one use.",
        "Use the boost to reach higher clouds and gain height.",
    ], "rocket"),
    ("POWER-UP", "Coin magnet", [
        "Land on a magnet cloud to activate coin attraction.",
        "For 15 seconds, nearby coins are collected automatically.",
        "Coins can be spent on character cosmetics this run.",
    ], "magnet"),
    ("SHOP", "Disaster counter equipment", [
        "Open C: Shop, then press TAB for disaster equipment.",
        "Buy the item that counters a specific natural disaster.",
        "Press G during events. Tennis rackets activate automatically.",
        "Each item protects for one event, then is consumed.",
        "Rare clouds offer rackets and whistles; rackets work automatically.",
    ], "coin"),
    ("COUNTER", "Umbrella: meteors", [
        "The umbrella protects you from falling meteors.",
        "Press G during the shower to open it for the whole event.",
        "Buy it in the shop or find it on a rare cloud.",
    ], "meteor"),
    ("COUNTER", "Boat: flooding", [
        "The boat protects against rising floodwater.",
        "Press G during rain; your boat appears as floodwater rises.",
        "It floats you safely through that flood only.",
    ], "rain"),
    ("COUNTER", "Lightning Rod: strikes", [
        "The lightning rod redirects the marked lightning bolt.",
        "Press G during the warning to redirect the bolt.",
        "It can also block one purple charged-cloud strike.",
    ], "lightning"),
    ("COUNTER", "Jacket: snow", [
        "The jacket keeps your normal movement speed in snow.",
        "Blue clouds still travel at their usual speed.",
        "The jacket is used for one snowstorm only.",
    ], "snow"),
    ("COUNTER", "Suction Shoes: wind", [
        "Suction shoes keep wind from pushing you sideways.",
        "You can move normally during a wind event.",
        "Suction shoes protect during one wind event.",
    ], "wind"),
    ("COUNTER", "Binoculars: fog", [
        "Press G during fog to activate your binoculars.",
        "Your character wears them; two large viewing lenses appear.",
        "They protect for that fog event, then are consumed.",
    ], "fog"),
    ("COLLECTIBLES", "Coins and cosmetics", [
        "Touch gold coins floating above clouds to collect them.",
        "Press C to shop for cosmetics and disaster equipment.",
        "Coins, cosmetics, and purchased gear reset each new run.",
        "Your leaderboard high score stays saved separately.",
    ], "coin"),
    ("OBSTACLE", "Flying birds", [
        "Birds fly horizontally across the screen.",
        "A collision pushes your character sideways and down.",
        "Keep your distance or jump over their flight path.",
    ], "bird"),
    ("GEAR", "Tennis racket", [
        "Buy a racket or find one on a rare cloud.",
        "The racket AUTOMATICALLY swings when a star gets too close.",
        "The star flies away, and the racket is consumed.",
    ], "star"),
    ("GEAR", "Bird whistle", [
        "Get near a flying bird and press G with a whistle.",
        "That bird becomes your friendly companion.",
        "Watch your pet fight the next nearby bird in an animated battle.",
        "The whistle is used once when you tame the bird.",
    ], "bird"),
    ("OBSTACLE", "Airplanes", [
        "Planes fly through the sky as you climb.",
        "Touching an airplane removes up to 250 score points.",
        "The deduction is permanent, even if you keep climbing.",
    ], "plane"),
    ("OBSTACLE", "Shooting stars", [
        "A shooting star moves quickly across the screen.",
        "Touching one ends your run immediately.",
        "Dodge shooting stars: touching one ends the run.",
    ], "star"),
    ("DISASTER", "Meteor shower", [
        "A warning appears before the meteor shower begins.",
        "Meteors rain down for 10 seconds; dodge while climbing.",
        "An umbrella protects you for one meteor shower.",
    ], "meteor"),
    ("DISASTER", "Rain and flood", [
        "Rain raises floodwater from the bottom of the screen.",
        "Climb higher so the water does not reach your feet.",
        "A boat can keep you afloat for one flood event.",
    ], "rain"),
    ("DISASTER", "Snowstorm", [
        "Snow slows your character's horizontal movement.",
        "Moving blue clouds still travel at their normal speed.",
        "A jacket prevents slowdown for one snowstorm.",
    ], "snow"),
    ("DISASTER", "Lightning strike", [
        "A red vertical warning lane appears before lightning strikes.",
        "Move left or right to get out of the marked lane.",
        "The bolt strikes that lane once; touching it ends the run.",
        "A lightning rod blocks one lightning strike.",
    ], "lightning"),
    ("DISASTER", "Dense fog", [
        "Thick white-gray fog covers most of the screen.",
        "Visibility is very low, but clouds and hazards still move.",
        "The fog clears after a few seconds.",
        "Binoculars create a clearer two-lens view through fog.",
    ], "fog"),
    ("DISASTER", "Wind gust", [
        "A gentle wind blows from the right side of the screen.",
        "It slowly pushes your character toward the left for 7 seconds.",
        "Hold Right / D to move against it, or use it to drift left.",
        "Suction shoes prevent wind from pushing you left.",
    ], "wind"),
    ("GOAL", "Set a high score", [
        "Keep climbing and survive as long as you can.",
        "Your best scores are saved to the local leaderboard.",
        "Press L to view scores; reset from the leaderboard menu.",
        "Press T to return to the game or main menu.",
    ], "trophy"),
]


def tutorial_buttons():
    """Clickable rectangles used both by the renderer and event handler."""
    return (pygame.Rect(116, 493, 157, 52),
            pygame.Rect(527, 493, 157, 52),
            pygame.Rect(688, 54, 40, 40))


def draw_tutorial_illustration(kind, elapsed):
    """Large illustrations for each page, drawn without PNG dependencies."""
    cx, cy = WIDTH // 2, 286
    art = pygame.Rect(135, 202, 530, 173)
    pygame.draw.rect(screen, (224, 241, 253), art, border_radius=18)
    pygame.draw.rect(screen, (185, 217, 240), art, 2, border_radius=18)
    t = math.sin(elapsed * 2.5)
    if kind in ("welcome", "controls", "clouds"):
        sprites = ["normal", "moving", "storm"] if kind == "clouds" else ["normal", "moving"]
        xs = ([187, 338, 489] if len(sprites) == 3 else [260, 444])
        for x, k in zip(xs, sprites):
            sprite = pygame.transform.smoothscale(CLOUD_SPRITES[k], (145, 72))
            screen.blit(sprite, (x - 18, 271 + round(3*t)))
        pygame.draw.circle(screen, (255, 205, 140), (cx, 244), 17)
        pygame.draw.rect(screen, (228, 96, 92), (cx - 16, 261, 32, 31), border_radius=8)
        if kind == "controls":
            pygame.draw.line(screen, (43, 96, 155), (cx - 70, cy), (cx - 115, cy), 5)
            pygame.draw.line(screen, (43, 96, 155), (cx + 70, cy), (cx + 115, cy), 5)
    elif kind == "combat":
        # Cartoon blaster pickup and a protective vest with a projectile.
        pygame.draw.rect(screen, (50, 66, 92), (245, 250, 100, 24), border_radius=6)
        pygame.draw.rect(screen, (230, 101, 78), (315, 254, 49, 15), border_radius=4)
        pygame.draw.polygon(screen, (55, 72, 99), [(275, 269), (295, 269), (289, 312), (277, 312)])
        pygame.draw.line(screen, (255, 193, 83), (366, 261), (416, 261), 5)
        pygame.draw.ellipse(screen, (255, 246, 160), (412, 253, 20, 14))
        pygame.draw.polygon(screen, (51, 176, 129),
                            [(490, 237), (525, 249), (545, 238), (557, 253), (548, 329), (491, 329), (480, 253)])
        pygame.draw.line(screen, WHITE, (519, 258), (519, 312), 9)
    elif kind == "charged":
        upper = pygame.transform.smoothscale(CLOUD_SPRITES["charged"], (170, 80))
        lower = pygame.transform.smoothscale(CLOUD_SPRITES["normal"], (170, 80))
        screen.blit(upper, (cx - 85, 205))
        screen.blit(lower, (cx - 85, 304))
        pygame.draw.line(screen, (243, 84, 91), (cx, 270), (cx, 311), 3)
        pygame.draw.polygon(screen, (255, 220, 75), [
            (cx + 5, 264), (cx - 15, 289), (cx, 289),
            (cx - 8, 316), (cx + 23, 280), (cx + 6, 280)
        ])
    elif kind == "rocket":
        pygame.draw.polygon(screen, (250, 250, 255), [(cx, 219), (cx-23, 302), (cx+23, 302)])
        pygame.draw.polygon(screen, (236, 70, 76), [(cx, 219), (cx-14, 267), (cx+14, 267)])
        pygame.draw.circle(screen, (75, 184, 235), (cx, 281), 9)
        pygame.draw.polygon(screen, (255, 153, 49), [(cx-17, 302), (cx, 348 + round(8*t)), (cx+17, 302)])
    elif kind == "magnet":
        pygame.draw.arc(screen, (234, 77, 120), (cx-48, 221, 96, 100), math.pi, 2*math.pi, 16)
        pygame.draw.rect(screen, (234, 77, 120), (cx-48, 265, 18, 43))
        pygame.draw.rect(screen, (234, 77, 120), (cx+30, 265, 18, 43))
        for x, y in [(260, 255), (510, 279), (290, 337)]:
            pygame.draw.circle(screen, (250, 198, 57), (x, y), 16)
            pygame.draw.circle(screen, (255, 235, 139), (x, y), 10, 3)
    elif kind == "coin":
        pygame.draw.circle(screen, (194, 122, 36), (cx, cy), 65)
        pygame.draw.circle(screen, (255, 211, 65), (cx, cy-5), 59)
        pygame.draw.circle(screen, (255, 240, 145), (cx, cy-5), 42, 6)
        coin_text = big_font.render("$", True, (187, 117, 25))
        screen.blit(coin_text, coin_text.get_rect(center=(cx, cy-5)))
    elif kind in ("bird", "plane"):
        if kind == "bird":
            pygame.draw.ellipse(screen, (73, 84, 126), (cx-62, cy-25, 125, 55))
            pygame.draw.polygon(screen, (125, 145, 192), [(cx-13, cy-10), (cx-120, cy-75+round(t*13)), (cx-53, cy+22)])
            pygame.draw.polygon(screen, (125, 145, 192), [(cx+13, cy-10), (cx+120, cy-75+round(t*13)), (cx+53, cy+22)])
            pygame.draw.polygon(screen, (255, 190, 62), [(cx+60, cy-6), (cx+92, cy+3), (cx+60, cy+13)])
            pygame.draw.circle(screen, WHITE, (cx+43, cy-8), 6)
        else:
            pygame.draw.ellipse(screen, (237, 97, 79), (cx-95, cy-18, 190, 42))
            pygame.draw.polygon(screen, (209, 228, 242), [(cx-20, cy-7), (cx+18, cy-83), (cx+72, cy-83), (cx+36, cy-5)])
            pygame.draw.polygon(screen, (155, 186, 217), [(cx-20, cy+8), (cx+18, cy+70), (cx+72, cy+70), (cx+36, cy+9)])
    elif kind in ("star", "meteor"):
        if kind == "meteor":
            pygame.draw.polygon(screen, (255, 131, 48), [(cx-10, 220), (cx+48, 265), (cx+22, 323), (cx-38, 249)])
            pygame.draw.circle(screen, (117, 85, 84), (cx+20, 303), 29)
            pygame.draw.circle(screen, (248, 162, 80), (cx+12, 298), 12)
        else:
            pts = []
            for i in range(10):
                angle = -math.pi/2 + i*math.pi/5
                r = 65 if i % 2 == 0 else 28
                pts.append((round(cx+math.cos(angle)*r), round(cy+math.sin(angle)*r)))
            pygame.draw.polygon(screen, (255, 214, 71), pts)
            pygame.draw.polygon(screen, WHITE, pts, 4)
    elif kind == "rain":
        pygame.draw.rect(screen, (42, 139, 212), (137, 303, 526, 70), border_radius=15)
        for i in range(18):
            x = 156 + i*28
            y = 211 + ((i*31 + int(elapsed*140)) % 90)
            pygame.draw.line(screen, (49, 125, 213), (x, y), (x-8, y+19), 3)
    elif kind == "snow":
        for i in range(32):
            x = 154 + (i*67) % 490
            y = 220 + ((i*43 + int(elapsed*25)) % 135)
            pygame.draw.circle(screen, WHITE, (x, y), 4)
            pygame.draw.circle(screen, (126, 181, 216), (x, y), 4, 1)
        cloud = pygame.transform.smoothscale(CLOUD_SPRITES["normal"], (180, 78))
        screen.blit(cloud, (310, 266))
    elif kind == "lightning":
        pygame.draw.rect(screen, (248, 119, 116), (cx - 32, 208, 64, 162), 3)
        pygame.draw.polygon(screen, (255, 223, 88), [(cx+12, 214), (cx-26, 278), (cx+3, 278), (cx-21, 354), (cx+59, 266), (cx+21, 266)])
        pygame.draw.polygon(screen, (248, 181, 44), [(cx+12, 214), (cx-26, 278), (cx+3, 278), (cx-21, 354), (cx+59, 266), (cx+21, 266)], 3)
    elif kind == "wind":
        for i in range(5):
            yy = 230 + i * 28
            pygame.draw.line(screen, (75, 155, 212), (cx + 150, yy),
                             (cx - 130, yy), 4)
            pygame.draw.polygon(screen, (75, 155, 212), [
                (cx - 130, yy), (cx - 114, yy - 9), (cx - 114, yy + 9)
            ])
        draw_center("BREEZE FROM RIGHT TO LEFT", 353, small_font, (48, 110, 161))
    elif kind == "fog":
        for i in range(7):
            f = pygame.Surface((480, 32), pygame.SRCALPHA)
            pygame.draw.ellipse(f, (234, 239, 245, 200), (0, 0, 480, 32))
            screen.blit(f, (160 + (i % 2) * 22, 208 + i * 22))
        draw_center("VISIBILITY REDUCED", 281, small_font, (70, 86, 105))
    elif kind == "trophy":
        pygame.draw.rect(screen, (207, 149, 40), (cx-11, 321, 22, 24))
        pygame.draw.rect(screen, (207, 149, 40), (cx-45, 344, 90, 11), border_radius=4)
        pygame.draw.arc(screen, (232, 179, 58), (cx-69, 225, 138, 80), math.pi, 2*math.pi, 9)
        pygame.draw.polygon(screen, (255, 209, 74), [(cx-42, 225), (cx+42, 225), (cx+28, 309), (cx, 325), (cx-28, 309)])
        pygame.draw.circle(screen, (255, 245, 179), (cx, 272), 16)


def draw_tutorial(game, page=0):
    """Render a navigable tutorial with a visual for every power-up and event."""
    # Keep the underlying scene still while the tutorial is open.
    game.draw()
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((13, 30, 53, 180))
    screen.blit(shade, (0, 0))
    panel = pygame.Rect(70, 30, WIDTH-140, HEIGHT-60)
    pygame.draw.rect(screen, (250, 253, 255), panel, border_radius=20)
    pygame.draw.rect(screen, (126, 173, 211), panel, 2, border_radius=20)
    title_color = (27, 61, 98)
    secondary = (72, 105, 137)
    category, name, lines, illustration = TUTORIAL_PAGES[page]
    category_img = small_font.render(category, True, (46, 123, 178))
    screen.blit(category_img, category_img.get_rect(center=(WIDTH//2, 63)))
    title_img = medium_font.render(name, True, title_color)
    screen.blit(title_img, title_img.get_rect(center=(WIDTH//2, 112)))
    count_img = small_font.render(f"{page + 1} / {len(TUTORIAL_PAGES)}", True, secondary)
    screen.blit(count_img, count_img.get_rect(center=(WIDTH//2, 150)))
    # Navigation progress bar
    track = pygame.Rect(138, 175, 524, 7)
    pygame.draw.rect(screen, (213, 229, 242), track, border_radius=4)
    pygame.draw.rect(screen, (53, 148, 212),
                     (track.left, track.top, max(7, round(track.width*(page+1)/len(TUTORIAL_PAGES))), track.height), border_radius=4)
    draw_tutorial_illustration(illustration, pygame.time.get_ticks()/1000)
    text_font = pygame.font.SysFont("Arial", 20)
    start_y = 393 if len(lines) <= 3 else 385
    for i, line in enumerate(lines):
        line_img = text_font.render(line, True, title_color)
        screen.blit(line_img, line_img.get_rect(center=(WIDTH//2, start_y + i*25)))
    prev_btn, next_btn, close_btn = tutorial_buttons()
    pygame.draw.rect(screen, (221, 237, 248) if page > 0 else (232, 236, 240), prev_btn, border_radius=12)
    pygame.draw.rect(screen, (55, 137, 197) if page < len(TUTORIAL_PAGES)-1 else (38, 111, 157), next_btn, border_radius=12)
    pygame.draw.rect(screen, (237, 244, 250), close_btn, border_radius=11)
    for rect, label, color in [(prev_btn, "< Back", title_color),
                               (next_btn, "Next >" if page < len(TUTORIAL_PAGES)-1 else "Finish", WHITE),
                               (close_btn, "X", title_color)]:
        f = font if rect == close_btn else small_font
        img = f.render(label, True, color)
        screen.blit(img, img.get_rect(center=rect.center))
    hint = small_font.render("Left / Right: change page     T / Esc: close", True, secondary)
    screen.blit(hint, hint.get_rect(center=(WIDTH//2, 566)))


def menu_background(game):
    game.sky.draw(screen, 0, 0, pygame.time.get_ticks() / 1000)
    for cloud in game.clouds[:4]:
        cloud.draw(screen, 0)
