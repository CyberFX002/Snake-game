import os
import random
import sys
import time
import pygame

from src.data.game_data import (
    DIFFICULTIES,
    GOLD,
    MAPS,
    SNAKE_COLORS,
    SUCCESS,
    WHITE,
    get_theme_rgb,
)
from src.game.game import (
    Game,
    SCREEN_GAME,
    SCREEN_GAME_OVER,
    SCREEN_HIGH_SCORE,
    SCREEN_INSTRUCTIONS,
    SCREEN_LEADERBOARD,
    SCREEN_MENU,
    SCREEN_PAUSE,
    SCREEN_SETTINGS,
    SCREEN_WELCOME,
)
from src.game.snake import DOWN, LEFT, RIGHT, UP
from src.screens.screens import (
    draw_game_over_screen,
    draw_game_screen,
    draw_high_score_screen,
    draw_instructions_screen,
    draw_leaderboard_screen,
    draw_menu_screen,
    draw_name_modal,
    draw_pause_screen,
    draw_settings_screen,
    draw_welcome_screen,
)
from src.screens.widgets import TextInput, load_font

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 760
FPS = 60


# Loads the snake logo image if present
def load_logo():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(base_dir, "assets", "images", "snake-logo.jpg")
    if os.path.exists(logo_path):
        try:
            raw = pygame.image.load(logo_path).convert()
            big = pygame.transform.smoothscale(raw, (470, 470))
            small = pygame.transform.smoothscale(raw, (38, 38))
            return big, small
        except Exception:
            return None, None
    return None, None


# Builds confetti particles for the new high score celebration
def make_confetti(accent_rgb):
    colors = [accent_rgb, WHITE, SUCCESS, GOLD, (86, 182, 255)]
    pieces = []
    for i in range(48):
        pieces.append(
            {
                "x": random.uniform(0, WINDOW_WIDTH),
                "y": random.uniform(-WINDOW_HEIGHT, 0),
                "w": random.randint(8, 15),
                "h": random.randint(10, 20),
                "color": colors[i % len(colors)],
                "fall": random.uniform(120, 240),
                "drift": random.uniform(18, 60),
                "speed": random.uniform(1.5, 3.8),
                "phase": random.uniform(0, 6.28),
            }
        )
    return pieces


# Creates the font dictionary used across all screens
def create_fonts():
    return {
        "brand": load_font(22, bold=True),
        "eyebrow": load_font(12, bold=True),
        "title": load_font(60, bold=True),
        "heading": load_font(36, bold=True),
        "lead": load_font(20, bold=False),
        "body": load_font(18, bold=False),
        "body_bold": load_font(18, bold=True),
        "small": load_font(14, bold=False),
        "small_bold": load_font(14, bold=True),
        "big_score": load_font(96, bold=True),
    }


def main():
    pygame.init()
    pygame.key.set_repeat(350, 45)
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("SNAKE")
    clock = pygame.time.Clock()

    fonts = create_fonts()
    logo_big, logo_small = load_logo()
    game = Game()

    # Screen UI state
    show_name_modal = False
    name_box = TextInput("", max_length=18)
    name_error = ""

    show_filters = False
    diff_filter = "All"
    map_filter = "All"

    settings_draft = game.settings.to_dict()
    settings_name_box = TextInput(settings_draft["player_name"], max_length=18)

    celebration_start = 0.0
    confetti = []
    buttons = {}

    running = True
    while running:
        now = time.time()
        mouse_pos = pygame.mouse.get_pos()

        # Preview theme live while editing settings
        active_color = game.settings.snake_color
        if game.current_screen == SCREEN_SETTINGS:
            active_color = settings_draft["snake_color"]
        accent_rgb, accent_hover = get_theme_rgb(active_color)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if show_name_modal:
                    if event.key == pygame.K_ESCAPE:
                        show_name_modal = False
                        name_box.focused = False
                        name_error = ""
                    elif event.key == pygame.K_RETURN:
                        cleaned = name_box.text.strip()
                        if cleaned == "":
                            name_error = "Enter your name to start playing."
                        else:
                            game.set_player_name(cleaned)
                            show_name_modal = False
                            name_box.focused = False
                            name_error = ""
                            game.start_new_game()
                    else:
                        if name_box.handle_key(event):
                            name_error = ""
                    continue

                if game.current_screen == SCREEN_WELCOME:
                    if event.key != pygame.K_TAB:
                        game.navigate(SCREEN_MENU)

                elif game.current_screen == SCREEN_GAME:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        game.session.handle_direction(UP)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        game.session.handle_direction(DOWN)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        game.session.handle_direction(LEFT)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        game.session.handle_direction(RIGHT)
                    elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                        game.pause_game()

                elif game.current_screen == SCREEN_PAUSE:
                    if event.key in (pygame.K_ESCAPE, pygame.K_p):
                        game.resume_game()
                    elif event.key == pygame.K_r:
                        game.start_new_game()

                elif game.current_screen == SCREEN_HIGH_SCORE:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                        game.navigate(SCREEN_GAME_OVER)

                elif game.current_screen == SCREEN_GAME_OVER:
                    if event.key in (pygame.K_RETURN, pygame.K_r):
                        game.start_new_game()

                elif game.current_screen == SCREEN_SETTINGS and settings_name_box.focused:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                        settings_name_box.focused = False
                        settings_name_box.select_anchor = None
                    else:
                        settings_name_box.handle_key(event)
                        settings_draft["player_name"] = settings_name_box.text

            elif event.type == pygame.MOUSEMOTION:
                if show_name_modal:
                    name_box.handle_mouse_drag(event.pos, fonts["body"])
                elif game.current_screen == SCREEN_SETTINGS:
                    settings_name_box.handle_mouse_drag(event.pos, fonts["body"])

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if show_name_modal:
                    name_box.handle_mouse_up()
                elif game.current_screen == SCREEN_SETTINGS:
                    settings_name_box.handle_mouse_up()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                if show_name_modal:
                    if buttons.get("name_input") and buttons["name_input"].collidepoint(pos):
                        name_box.handle_mouse_down(pos, fonts["body"])
                    elif "start" in buttons and buttons["start"].collidepoint(pos):
                        cleaned = name_box.text.strip()
                        if cleaned == "":
                            name_error = "Enter your name to start playing."
                            name_box.focused = True
                        else:
                            game.set_player_name(cleaned)
                            show_name_modal = False
                            name_box.focused = False
                            name_error = ""
                            game.start_new_game()
                    elif "cancel" in buttons and buttons["cancel"].collidepoint(pos):
                        show_name_modal = False
                        name_box.focused = False
                        name_error = ""
                    else:
                        name_box.focused = False
                        name_box.select_anchor = None
                    continue

                if game.current_screen == SCREEN_WELCOME:
                    if buttons.get("continue") and buttons["continue"].collidepoint(pos):
                        game.navigate(SCREEN_MENU)
                    elif buttons.get("instructions") and buttons["instructions"].collidepoint(pos):
                        game.navigate(SCREEN_INSTRUCTIONS)
                    elif buttons.get("brand") and buttons["brand"].collidepoint(pos):
                        game.navigate(SCREEN_MENU)

                elif game.current_screen == SCREEN_MENU:
                    if buttons.get("play") and buttons["play"].collidepoint(pos):
                        game.settings.play_click()
                        show_name_modal = True
                        initial = "" if game.player.name == "Player" else game.player.name
                        name_box.set_text(initial, select_all=True)
                        name_box.focused = True
                        name_error = ""
                    elif buttons.get("instructions") and buttons["instructions"].collidepoint(pos):
                        game.navigate(SCREEN_INSTRUCTIONS)
                    elif buttons.get("leaderboard") and buttons["leaderboard"].collidepoint(pos):
                        game.navigate(SCREEN_LEADERBOARD)
                    elif buttons.get("settings") and buttons["settings"].collidepoint(pos):
                        settings_draft = game.settings.to_dict()
                        settings_name_box.set_text(settings_draft["player_name"], select_all=False)
                        settings_name_box.focused = False
                        game.navigate(SCREEN_SETTINGS)
                    elif buttons.get("exit") and buttons["exit"].collidepoint(pos):
                        game.navigate(SCREEN_WELCOME)

                elif game.current_screen == SCREEN_INSTRUCTIONS:
                    if (buttons.get("back") and buttons["back"].collidepoint(pos)) or (
                        buttons.get("brand") and buttons["brand"].collidepoint(pos)
                    ):
                        game.navigate(SCREEN_MENU)

                elif game.current_screen == SCREEN_GAME:
                    if buttons.get("pause") and buttons["pause"].collidepoint(pos):
                        game.pause_game()
                    elif buttons.get("brand") and buttons["brand"].collidepoint(pos):
                        game.navigate(SCREEN_MENU)

                elif game.current_screen == SCREEN_PAUSE:
                    if buttons.get("resume") and buttons["resume"].collidepoint(pos):
                        game.resume_game()
                    elif buttons.get("restart") and buttons["restart"].collidepoint(pos):
                        game.start_new_game()
                    elif (buttons.get("menu") and buttons["menu"].collidepoint(pos)) or (
                        buttons.get("brand") and buttons["brand"].collidepoint(pos)
                    ):
                        game.navigate(SCREEN_MENU)
                    elif buttons.get("exit") and buttons["exit"].collidepoint(pos):
                        game.navigate(SCREEN_WELCOME)

                elif game.current_screen == SCREEN_HIGH_SCORE:
                    if buttons.get("skip") and buttons["skip"].collidepoint(pos):
                        game.navigate(SCREEN_GAME_OVER)

                elif game.current_screen == SCREEN_GAME_OVER:
                    if buttons.get("play_again") and buttons["play_again"].collidepoint(pos):
                        game.start_new_game()
                    elif (buttons.get("menu") and buttons["menu"].collidepoint(pos)) or (
                        buttons.get("brand") and buttons["brand"].collidepoint(pos)
                    ):
                        game.navigate(SCREEN_MENU)

                elif game.current_screen == SCREEN_LEADERBOARD:
                    if (buttons.get("back") and buttons["back"].collidepoint(pos)) or (
                        buttons.get("brand") and buttons["brand"].collidepoint(pos)
                    ):
                        game.navigate(SCREEN_MENU)
                    elif buttons.get("toggle_filter") and buttons["toggle_filter"].collidepoint(pos):
                        show_filters = not show_filters
                    for diff in ["All"] + DIFFICULTIES:
                        key = "diff_" + diff
                        if buttons.get(key) and buttons[key].collidepoint(pos):
                            diff_filter = diff
                    for map_name in ["All"] + MAPS:
                        key = "map_" + map_name
                        if buttons.get(key) and buttons[key].collidepoint(pos):
                            map_filter = map_name

                elif game.current_screen == SCREEN_SETTINGS:
                    if buttons.get("name_input") and buttons["name_input"].collidepoint(pos):
                        settings_name_box.handle_mouse_down(pos, fonts["body"])
                    else:
                        settings_name_box.focused = False
                        settings_name_box.select_anchor = None
                        if buttons.get("toggle_sound") and buttons["toggle_sound"].collidepoint(pos):
                            settings_draft["sound_enabled"] = not settings_draft["sound_enabled"]
                        elif buttons.get("save") and buttons["save"].collidepoint(pos):
                            settings_draft["player_name"] = settings_name_box.text
                            game.settings.update(settings_draft)
                            game.set_player_name(game.settings.player_name)
                            game.navigate(SCREEN_MENU)
                        elif (
                            (buttons.get("cancel") and buttons["cancel"].collidepoint(pos))
                            or (buttons.get("back") and buttons["back"].collidepoint(pos))
                            or (buttons.get("brand") and buttons["brand"].collidepoint(pos))
                        ):
                            game.navigate(SCREEN_MENU)
                        else:
                            for diff in DIFFICULTIES:
                                key = "diff_" + diff
                                if buttons.get(key) and buttons[key].collidepoint(pos):
                                    settings_draft["difficulty"] = diff
                            for map_name in MAPS:
                                key = "map_" + map_name
                                if buttons.get(key) and buttons[key].collidepoint(pos):
                                    settings_draft["map"] = map_name
                            for swatch in SNAKE_COLORS:
                                key = "color_" + swatch["value"]
                                if buttons.get(key) and buttons[key].collidepoint(pos):
                                    settings_draft["snake_color"] = swatch["value"]

        # Update active gameplay tick
        if game.current_screen == SCREEN_GAME:
            game.session.expire_bonus_if_needed(now)
            interval = game.session.level_manager.get_tick_seconds()
            if now >= game.session.last_tick_time + interval:
                game.session.last_tick_time = now
                ended = game.session.step(now)
                if ended:
                    summary = game.finish_session()
                    if summary["new_high_score"]:
                        celebration_start = now
                        confetti = make_confetti(accent_rgb)

        # Auto-advance high score celebration after 5 seconds
        if game.current_screen == SCREEN_HIGH_SCORE:
            if now - celebration_start >= 5.0:
                game.navigate(SCREEN_GAME_OVER)

        # Draw current screen
        if game.current_screen == SCREEN_WELCOME:
            buttons = draw_welcome_screen(screen, WINDOW_WIDTH, WINDOW_HEIGHT, fonts, accent_rgb, accent_hover, logo_big, logo_small, mouse_pos)
        elif game.current_screen == SCREEN_MENU:
            buttons = draw_menu_screen(screen, WINDOW_WIDTH, WINDOW_HEIGHT, fonts, accent_rgb, accent_hover, logo_small, mouse_pos)
            if show_name_modal:
                buttons = draw_name_modal(
                    screen,
                    WINDOW_WIDTH,
                    WINDOW_HEIGHT,
                    fonts,
                    accent_rgb,
                    accent_hover,
                    name_box,
                    name_error,
                    game.settings.difficulty,
                    game.settings.map,
                    mouse_pos,
                )
        elif game.current_screen == SCREEN_INSTRUCTIONS:
            buttons = draw_instructions_screen(screen, WINDOW_WIDTH, WINDOW_HEIGHT, fonts, accent_rgb, logo_small, mouse_pos)
        elif game.current_screen == SCREEN_GAME:
            buttons = draw_game_screen(screen, WINDOW_WIDTH, WINDOW_HEIGHT, fonts, accent_rgb, logo_small, game.session.get_render_state(now), mouse_pos)
        elif game.current_screen == SCREEN_PAUSE:
            buttons = draw_pause_screen(screen, WINDOW_WIDTH, WINDOW_HEIGHT, fonts, accent_rgb, accent_hover, logo_small, game.session.get_render_state(now), mouse_pos)
        elif game.current_screen == SCREEN_HIGH_SCORE:
            elapsed = now - celebration_start
            buttons = draw_high_score_screen(
                screen,
                WINDOW_WIDTH,
                WINDOW_HEIGHT,
                fonts,
                accent_rgb,
                accent_hover,
                game.player.name,
                game.last_summary["score"],
                confetti,
                elapsed,
                mouse_pos,
            )
        elif game.current_screen == SCREEN_GAME_OVER:
            buttons = draw_game_over_screen(
                screen,
                WINDOW_WIDTH,
                WINDOW_HEIGHT,
                fonts,
                accent_rgb,
                accent_hover,
                logo_small,
                game.last_summary,
                game.player.name,
                mouse_pos,
            )
        elif game.current_screen == SCREEN_LEADERBOARD:
            entries = game.leaderboard.get_entries(diff_filter, map_filter)
            buttons = draw_leaderboard_screen(
                screen,
                WINDOW_WIDTH,
                WINDOW_HEIGHT,
                fonts,
                accent_rgb,
                accent_hover,
                logo_small,
                entries,
                show_filters,
                diff_filter,
                map_filter,
                mouse_pos,
            )
        elif game.current_screen == SCREEN_SETTINGS:
            buttons = draw_settings_screen(
                screen,
                WINDOW_WIDTH,
                WINDOW_HEIGHT,
                fonts,
                settings_draft,
                settings_name_box,
                accent_rgb,
                accent_hover,
                logo_small,
                mouse_pos,
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
