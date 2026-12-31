"""Launch Cloudflight from this file: python main.py"""
from __future__ import annotations
from shared import *
from endless import Game
from multiplayer import MultiplayerGame
from level import CoopLevelGame, draw_level_select
from tutorial import TUTORIAL_PAGES, tutorial_buttons, draw_tutorial, menu_background

def main():
    game = Game()
    multiplayer = None
    coop = None
    multiplayer_name = ""
    username = ""
    state = "username"
    old_state = "menu"
    tutorial_return_state = "playing"
    tutorial_page = 0
    leaderboard_error = None
    running = True
    pygame.key.start_text_input()

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.033)
        jump = False
        jumps = [False, False]
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.TEXTINPUT and state in ("username", "multiplayer_setup"):
                entered = ''.join(c for c in event.text if c.isalnum() or c in '_- ')
                if state == "username":
                    username = (username + entered)[:16]
                else:
                    multiplayer_name = (multiplayer_name + entered)[:16]
            elif event.type == pygame.KEYDOWN:
                key = event.key
                if key == pygame.K_t and state in ("menu", "playing", "gameover", "shop", "leaderboard", "multiplayer", "multiplayer_setup", "tutorial"):
                    if state == "tutorial":
                        state = tutorial_return_state
                    else:
                        tutorial_return_state = state
                        tutorial_page = 0
                        state = "tutorial"
                elif state == "tutorial":
                    if key == pygame.K_ESCAPE:
                        state = tutorial_return_state
                    elif key in (pygame.K_RIGHT, pygame.K_d, pygame.K_SPACE, pygame.K_RETURN):
                        if tutorial_page == len(TUTORIAL_PAGES) - 1:
                            state = tutorial_return_state
                        else:
                            tutorial_page += 1
                    elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_BACKSPACE):
                        tutorial_page = max(0, tutorial_page - 1)
                elif state == "username":
                    if key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif key == pygame.K_RETURN and username.strip():
                        username = username.strip()
                        pygame.key.stop_text_input()
                        tutorial_return_state = "menu"
                        tutorial_page = 1
                        state = "tutorial"
                    elif key == pygame.K_ESCAPE:
                        running = False
                elif state == "multiplayer_setup":
                    if key == pygame.K_BACKSPACE:
                        multiplayer_name = multiplayer_name[:-1]
                    elif key == pygame.K_RETURN:
                        player_two = multiplayer_name.strip() or "Player 2"
                        multiplayer = MultiplayerGame(username, player_two)
                        pygame.key.stop_text_input()
                        tutorial_return_state = "multiplayer"
                        tutorial_page = 0
                        state = "tutorial"
                    elif key == pygame.K_ESCAPE:
                        pygame.key.stop_text_input()
                        state = "menu"
                elif state == "level_select":
                    if key in (pygame.K_1, pygame.K_RETURN):
                        coop = CoopLevelGame(username, "Player 2")
                        state = "level_play"
                    elif key in (pygame.K_ESCAPE, pygame.K_m):
                        state = "menu"
                elif state == "level_play":
                    if coop.game_over:
                        if key in (pygame.K_r, pygame.K_RETURN):
                            coop.reset()
                        elif key in (pygame.K_m, pygame.K_ESCAPE):
                            state = "level_select"
                        continue
                    if key == pygame.K_w:
                        jumps[0] = True
                    elif key == pygame.K_UP:
                        jumps[1] = True
                    elif key == pygame.K_e:
                        coop.interact(0)
                    elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        coop.interact(1)
                    elif key == pygame.K_h:
                        coop.show_help = not coop.show_help
                    elif key == pygame.K_r:
                        coop.reset()
                    elif key in (pygame.K_m, pygame.K_ESCAPE):
                        state = "level_select"
                elif state == "multiplayer":
                    if key == pygame.K_m:
                        state = "menu"
                    elif key == pygame.K_r:
                        multiplayer.reset()
                    elif key == pygame.K_k:
                        multiplayer.push_enabled = not multiplayer.push_enabled
                    elif key == pygame.K_w:
                        jumps[0] = True
                    elif key == pygame.K_UP:
                        jumps[1] = True
                    elif key == pygame.K_f:
                        multiplayer.shove(0)
                    elif key == pygame.K_RSHIFT:
                        multiplayer.shove(1)
                    elif key == pygame.K_q:
                        multiplayer.fire(0)
                    elif key in (pygame.K_SLASH, pygame.K_RCTRL):
                        multiplayer.fire(1)
                elif state == "menu":
                    if key == pygame.K_n:
                        # Choose another player without restarting the program.
                        username = ""
                        pygame.key.start_text_input()
                        state = "username"
                    # Endless, multiplayer, and one hand-built cooperative level.
                    if key in (pygame.K_1, pygame.K_RETURN):
                        game.reset()
                        state = "playing"
                    elif key == pygame.K_3:
                        state = "level_select"
                    elif key == pygame.K_2:
                        multiplayer_name = ""
                        pygame.key.start_text_input()
                        state = "multiplayer_setup"
                    elif key == pygame.K_l:
                        old_state = "menu"
                        state = "leaderboard"
                    elif key == pygame.K_ESCAPE:
                        running = False
                elif state == "leaderboard":
                    if key == pygame.K_c:
                        leaderboard_error = None
                        # Never clear scores without asking for confirmation.
                        state = "confirm_reset"
                    elif key in (pygame.K_ESCAPE, pygame.K_l, pygame.K_RETURN):
                        state = old_state
                elif state == "confirm_reset":
                    if key == pygame.K_y:
                        leaderboard_error = reset_scores()
                        state = "leaderboard"
                    elif key in (pygame.K_n, pygame.K_ESCAPE):
                        state = "leaderboard"
                elif state == "shop":
                    if key in (pygame.K_c, pygame.K_ESCAPE):
                        state = "playing"
                    elif key == pygame.K_TAB:
                        game.shop_tab = ("equipment" if game.shop_tab == "cosmetics" else "cosmetics")
                        game.shop_message = ""
                    elif pygame.K_1 <= key <= pygame.K_8:
                        index = key - pygame.K_1
                        if game.shop_tab == "equipment":
                            items = list(COUNTER_ITEMS)
                        else:
                            items = ["cap", "crown", "halo"]
                        if index < len(items):
                            game.buy(items[index])
                elif state in ("playing", "gameover"):
                    if key == pygame.K_n:
                        # Save the current attempt before changing players.
                        # Completed games have already been recorded.
                        if state == "playing" and not game.recorded:
                            game.save_error = save_score(username, game.score)
                            game.recorded = True
                        game.paused = False
                        game.reset()
                        username = ""
                        pygame.key.start_text_input()
                        state = "username"
                    elif key == pygame.K_m:
                        game.paused = False
                        state = "menu"
                    elif key == pygame.K_l:
                        old_state = state
                        state = "leaderboard"
                    elif key == pygame.K_r:
                        game.reset()
                        state = "playing"
                    elif state == "playing":
                        if key == pygame.K_i:
                            game.inventory_open = not game.inventory_open
                        elif key == pygame.K_g and not game.paused:
                            game.use_gear()
                        elif key == pygame.K_c and not game.paused:
                            game.shop_message = ""
                            state = "shop"
                        elif key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                            jump = True
                        elif key == pygame.K_ESCAPE:
                            game.paused = not game.paused

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "tutorial":
                    prev_btn, next_btn, close_btn = tutorial_buttons()
                    if prev_btn.collidepoint(event.pos):
                        tutorial_page = max(0, tutorial_page - 1)
                    elif next_btn.collidepoint(event.pos):
                        if tutorial_page >= len(TUTORIAL_PAGES) - 1:
                            state = tutorial_return_state
                        else:
                            tutorial_page += 1
                    elif close_btn.collidepoint(event.pos):
                        state = tutorial_return_state
                elif state == "level_select":
                    if pygame.Rect(81, 157, 111, 57).collidepoint(event.pos):
                        coop = CoopLevelGame(username, "Player 2")
                        state = "level_play"
                elif state == "menu":
                    if pygame.Rect(110, 383, 580, 52).collidepoint(event.pos):
                        state = "level_select"
                    elif pygame.Rect(110, 247, 580, 52).collidepoint(event.pos):
                        game.reset()
                        state = "playing"
                    elif pygame.Rect(110, 315, 580, 52).collidepoint(event.pos):
                        multiplayer_name = ""
                        pygame.key.start_text_input()
                        state = "multiplayer_setup"

        if state == "level_play":
            coop.update(dt, jumps)
            coop.draw()
            pygame.display.flip()
        elif state == "level_select":
            draw_level_select(game)
            pygame.display.flip()
        elif state == "multiplayer":
            multiplayer.update(dt, jumps)
            multiplayer.draw()
            pygame.display.flip()
        elif state == "playing":
            game.update(dt, jump)
            if game.game_over:
                if not game.recorded:
                    game.save_error = save_score(username, game.score)
                    game.recorded = True
                state = "gameover"
            game.draw()
            # Large, readable player and mode labels in the upper-right.
            player_label = font.render(f"Player: {username}", True, (20, 52, 79))
            mode_label = font.render("Mode: Endless", True, (20, 52, 79))
            panel_width = max(max(player_label.get_width(), mode_label.get_width()) + 28, 250)
            panel_x = WIDTH - panel_width - 12
            panel = pygame.Surface((panel_width, 101), pygame.SRCALPHA)
            panel.fill((255, 255, 255, 220))
            screen.blit(panel, (panel_x, 10))
            screen.blit(player_label, (panel_x + 14, 13))
            screen.blit(mode_label, (panel_x + 14, 49))
            swap_hint = small_font.render("N: switch player", True, (34, 77, 103))
            screen.blit(swap_hint, (panel_x + 14, 81))
            pygame.display.flip()
        elif state == "gameover":
            game.draw()
            pygame.display.flip()
        elif state == "shop":
            game.draw_shop()
            pygame.display.flip()
        elif state == "tutorial":
            draw_tutorial(game, tutorial_page)
            pygame.display.flip()
        else:
            menu_background(game)
            veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            veil.fill((20, 41, 83, 135))
            screen.blit(veil, (0, 0))
            if state == "multiplayer_setup":
                draw_center("MULTIPLAYER", 125, big_font)
                draw_center(f"Player 1: {username}", 213, medium_font)
                draw_center("Enter Player 2 username", 272, font)
                pygame.draw.rect(screen, WHITE, (220, 316, 360, 58), border_radius=12)
                input_text = font.render(multiplayer_name + ('|' if pygame.time.get_ticks() // 500 % 2 else ''), True, (30, 58, 83))
                screen.blit(input_text, (236, 328))
                draw_center("Enter: tutorial, then match     Esc: back", 422, small_font)
                draw_center("P1: WASD, F punch, Q shoot   P2: Arrows, Shift punch, / shoot", 465, small_font)
            elif state == "username":
                draw_center("CLOUDFLIGHT", 114, big_font)
                draw_center("Enter your username", 213, medium_font)
                pygame.draw.rect(screen, WHITE, (220, 258, 360, 58), border_radius=12)
                input_text = font.render(username + ('|' if pygame.time.get_ticks() // 500 % 2 else ''),
                                         True, (30, 58, 83))
                screen.blit(input_text, (236, 269))
                draw_center("Press Enter to choose a mode", 366, font)
            elif state == "menu":
                draw_center("CLOUDFLIGHT", 110, big_font)
                draw_center(f"Welcome, {username}! Select a mode:", 188, font)
                for text, y, enabled in [
                    ("1   Endless", 270, True),
                    ("2   Multiplayer", 338, True),
                    ("3   Level", 406, True),
                ]:
                    bg = (232, 245, 255) if enabled else (147, 163, 181)
                    ink = (23, 69, 107) if enabled else (72, 84, 101)
                    pygame.draw.rect(screen, bg, (110, y - 23, 580, 52), border_radius=13)
                    draw_center(text, y + 3, font, ink)
                draw_center("Level mode: two players cooperate to reach outer space", 485, small_font)
                draw_center("1: Endless     2: Multiplayer     3: Level", 513, small_font)
                draw_center("N: switch player   L: leaderboard   T: tutorial   Esc: quit", 546, small_font)
            elif state == "leaderboard":
                draw_leaderboard(load_scores(), 108)
                draw_center("C: clear leaderboard   Esc / L / Enter: back", 520, small_font)
                if leaderboard_error:
                    draw_center("Could not clear scores (check file permissions)", 552, small_font,
                                (255, 205, 175))
                else:
                    draw_center("Endless scores only; saved locally", 552, small_font)
            elif state == "confirm_reset":
                draw_center("CLEAR LEADERBOARD?", 175, medium_font)
                draw_center("This permanently erases ALL local high scores.", 252, font)
                draw_center("Press Y to confirm or N to cancel", 332, font)
            pygame.display.flip()

    pygame.key.stop_text_input()
    pygame.quit()


if __name__ == "__main__":
    main()
