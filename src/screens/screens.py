import math
import pygame

from src.data.game_data import (
    BG_COLOR,
    CARD_COLOR,
    DANGER,
    DIFFICULTIES,
    GOLD,
    LINE_COLOR,
    MAPS,
    OBSTACLE_COLOR,
    PANEL_COLOR,
    SNAKE_COLORS,
    SUCCESS,
    TEXT_MUTED,
    TEXT_SOFT,
    WHITE,
)
from src.game.game_board import GameBoard
from src.game.snake import RIGHT, UP
from src.screens.widgets import (
    draw_board,
    draw_button,
    draw_card,
    draw_chip,
    draw_header,
    draw_snake_arrow,
)

# Preview board used on the main menu
MENU_BOARD_STATE = {
    "cols": 20,
    "rows": 20,
    "direction": UP,
    "segments": [
        (11, 5), (11, 6), (11, 7), (10, 7), (9, 7), (8, 7),
        (8, 8), (8, 9), (8, 10), (7, 10), (6, 10), (5, 10),
        (5, 11), (5, 12), (4, 12), (3, 12),
    ],
    "obstacles": [
        (4, 4), (5, 4), (4, 5), (13, 12), (14, 12), (13, 13),
    ],
    "food": (11, 3),
    "bonus_food": (14, 7),
    "bonus_progress": 0.85,
    "hit_flash": False,
}

# Guide board used on the instructions screen
GUIDE_BOARD_STATE = {
    "cols": 20,
    "rows": 20,
    "direction": RIGHT,
    "segments": [
        (10, 7), (9, 7), (8, 7), (7, 7), (6, 7), (6, 8),
        (6, 9), (6, 10), (5, 10), (4, 10), (3, 10),
    ],
    "obstacles": [
        (12, 3), (13, 3), (12, 4), (13, 4), (3, 13),
        (4, 13), (5, 13), (13, 10), (14, 10), (13, 11),
    ],
    "food": (13, 7),
    "bonus_food": (8, 13),
    "bonus_progress": 0.75,
    "hit_flash": False,
}


# Builds a preview board matching the chosen map in settings
def build_preview_board(map_name):
    board = GameBoard(20, 20)
    board.load_map(map_name)
    return {
        "cols": 20,
        "rows": 20,
        "direction": RIGHT,
        "segments": [
            (10, 10), (9, 10), (8, 10), (7, 10), (6, 10),
            (6, 9), (6, 8), (6, 7), (5, 7), (4, 7),
        ],
        "obstacles": board.obstacles,
        "food": (13, 10),
        "bonus_food": (10, 6),
        "bonus_progress": 0.9,
        "hit_flash": False,
    }


# Helper to draw wrapped multi-line text
def draw_wrapped_text(surface, text, font, color, x, y, max_width, line_gap=6):
    words = text.split(" ")
    line = ""
    curr_y = y
    for word in words:
        if line == "":
            test = word
        else:
            test = line + " " + word
        if font.size(test)[0] <= max_width:
            line = test
        else:
            surf = font.render(line, True, color)
            surface.blit(surf, (x, curr_y))
            curr_y = curr_y + surf.get_height() + line_gap
            line = word
    if line != "":
        surf = font.render(line, True, color)
        surface.blit(surf, (x, curr_y))
        curr_y = curr_y + surf.get_height() + line_gap
    return curr_y


# Draws the Welcome Screen
def draw_welcome_screen(surface, width, height, fonts, accent_rgb, accent_hover, logo_big, logo_small, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    left_x = 84
    eyebrow = fonts["eyebrow"].render("CLASSIC ARCADE", True, accent_rgb)
    surface.blit(eyebrow, (left_x, 210))

    t1 = fonts["title"].render("Ready to", True, WHITE)
    t2 = fonts["title"].render("slither?", True, accent_rgb)
    surface.blit(t1, (left_x, 240))
    surface.blit(t2, (left_x, 308))

    desc = "Outsmart the walls, chase every bite, and climb the Top 10 across Classic, Neo Grid, and Maze arenas."
    next_y = draw_wrapped_text(surface, desc, fonts["lead"], TEXT_SOFT, left_x, 396, 480)

    continue_rect = pygame.Rect(left_x, next_y + 24, 290, 56)
    instructions_rect = pygame.Rect(left_x + 306, next_y + 24, 250, 56)
    draw_button(surface, continue_rect, "Press any key / Continue", fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=True)
    draw_button(surface, instructions_rect, "Quick view instructions", fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=False)

    # Borderless logo directly on dark background
    if logo_big is not None:
        lx = width - logo_big.get_width() - 80
        ly = (height + 72 - logo_big.get_height()) // 2
        surface.blit(logo_big, (lx, ly))

    return {
        "brand": brand_rect,
        "continue": continue_rect,
        "instructions": instructions_rect,
    }


# Draws the Main Menu Screen
def draw_menu_screen(surface, width, height, fonts, accent_rgb, accent_hover, logo_small, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    left_x = 84
    eyebrow = fonts["eyebrow"].render("THE CLASSIC ARCADE", True, accent_rgb)
    surface.blit(eyebrow, (left_x, 126))

    t_main = fonts["title"].render("SNAKE", True, WHITE)
    t_dot = fonts["title"].render(".", True, accent_rgb)
    surface.blit(t_main, (left_x, 154))
    surface.blit(t_dot, (left_x + t_main.get_width(), 154))

    desc = "Pick a map, dodge the obstacles, and chain every bite to climb the Top 10. Ready for another run?"
    draw_wrapped_text(surface, desc, fonts["lead"], TEXT_SOFT, left_x, 234, 460)

    buttons = {}
    items = [
        ("play", "Play", True, "right"),
        ("instructions", "Instructions", False, "right"),
        ("leaderboard", "Leaderboard", False, "right"),
        ("settings", "Settings", False, "right"),
        ("exit", "Exit", False, "up-right"),
    ]
    start_y = 324
    for i, (key, label, is_primary, arrow) in enumerate(items):
        rect = pygame.Rect(left_x, start_y + i * 68, 420, 56)
        draw_button(surface, rect, label, fonts["body_bold"], mouse_pos, accent_rgb, accent_hover, primary=is_primary, arrow=arrow, align_left=True)
        buttons[key] = rect

    # Preview board card on right side
    card_size = min(490, height - 150)
    card_rect = pygame.Rect(width - card_size - 90, (height + 72 - card_size) // 2, card_size, card_size)
    draw_card(surface, card_rect)
    board_rect = card_rect.inflate(-32, -32)
    draw_board(surface, board_rect, MENU_BOARD_STATE, accent_rgb)

    buttons["brand"] = brand_rect
    return buttons


# Draws the Instructions Screen
def draw_instructions_screen(surface, width, height, fonts, accent_rgb, logo_small, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    left_x = 70
    back_rect = pygame.Rect(left_x, 96, 220, 34)
    draw_snake_arrow(surface, left_x + 12, back_rect.centery, "left", accent_rgb, BG_COLOR, 18)
    back_label = fonts["small_bold"].render("Back to Main Menu", True, TEXT_SOFT)
    surface.blit(back_label, (left_x + 30, back_rect.centery - back_label.get_height() // 2))

    eyebrow = fonts["eyebrow"].render("HOW TO PLAY", True, accent_rgb)
    surface.blit(eyebrow, (left_x, 140))

    h1 = fonts["heading"].render("Learn the ", True, WHITE)
    h2 = fonts["heading"].render("rules", True, accent_rgb)
    surface.blit(h1, (left_x, 164))
    surface.blit(h2, (left_x + h1.get_width(), 164))

    draw_wrapped_text(
        surface,
        "Master the controls, dodge obstacles, and grab bonus food to rack up the highest score.",
        fonts["body"],
        TEXT_SOFT,
        left_x,
        220,
        520,
    )

    # Controls card
    c1_rect = pygame.Rect(left_x, 286, 540, 196)
    draw_card(surface, c1_rect)
    surface.blit(fonts["body_bold"].render("Controls", True, accent_rgb), (c1_rect.x + 24, c1_rect.y + 18))
    controls = [
        ("Move", "Use Arrow Keys or WASD to steer the snake."),
        ("Pause", "Press P or Esc to pause at any time."),
        ("Restart", "Restart quickly from the Pause or Game Over screen."),
    ]
    for i, (title, desc) in enumerate(controls):
        ry = c1_rect.y + 58 + i * 44
        pygame.draw.rect(surface, CARD_COLOR, (c1_rect.x + 24, ry, 28, 28), border_radius=8)
        pygame.draw.circle(surface, accent_rgb, (c1_rect.x + 38, ry + 14), 5)
        surface.blit(fonts["small_bold"].render(title, True, WHITE), (c1_rect.x + 64, ry - 2))
        surface.blit(fonts["small"].render(desc, True, TEXT_SOFT), (c1_rect.x + 64, ry + 16))

    # Scoring & Lives card
    c2_rect = pygame.Rect(left_x, 502, 540, 196)
    draw_card(surface, c2_rect)
    surface.blit(fonts["body_bold"].render("Scoring & Lives", True, accent_rgb), (c2_rect.x + 24, c2_rect.y + 18))
    scoring = [
        ("Food (+10)", "White food adds 10 points and grows your snake.", WHITE),
        ("Bonus Food (+25)", "Green bonus food gives 25 points, grab it before it vanishes.", SUCCESS),
        ("Lives (3 Total)", "Hitting a wall, obstacle, or your tail costs one life.", DANGER),
    ]
    for i, (title, desc, dot_color) in enumerate(scoring):
        ry = c2_rect.y + 58 + i * 44
        pygame.draw.rect(surface, CARD_COLOR, (c2_rect.x + 24, ry, 28, 28), border_radius=8)
        pygame.draw.circle(surface, dot_color, (c2_rect.x + 38, ry + 14), 6)
        surface.blit(fonts["small_bold"].render(title, True, WHITE), (c2_rect.x + 64, ry - 2))
        surface.blit(fonts["small"].render(desc, True, TEXT_SOFT), (c2_rect.x + 64, ry + 16))

    # Right side Playfield Guide
    right_rect = pygame.Rect(width - 590, 108, 520, height - 140)
    draw_card(surface, right_rect)
    surface.blit(fonts["body_bold"].render("Playfield Guide", True, accent_rgb), (right_rect.x + 26, right_rect.y + 20))
    board_size = 330
    board_rect = pygame.Rect(right_rect.centerx - board_size // 2, right_rect.y + 62, board_size, board_size)
    draw_board(surface, board_rect, GUIDE_BOARD_STATE, accent_rgb)

    # Legend below board
    ly = board_rect.bottom + 18
    legend = [
        ("Food (+10)", WHITE),
        ("Bonus (+25)", SUCCESS),
        ("Obstacle", OBSTACLE_COLOR),
    ]
    lx = right_rect.x + 74
    for text, color in legend:
        pygame.draw.circle(surface, color, (lx, ly + 8), 6)
        ls = fonts["small"].render(text, True, TEXT_SOFT)
        surface.blit(ls, (lx + 14, ly))
        lx = lx + 140

    # Three short tips
    tips = [
        ("1", "Avoid collisions", "Watch out for walls, obstacles, and your own tail."),
        ("2", "Manage speed", "The snake speeds up as your score climbs."),
        ("3", "Beat the high score", "Top runs are ranked by score, difficulty, map, and date."),
    ]
    for i, (num, title, desc) in enumerate(tips):
        ty = ly + 42 + i * 44
        badge = pygame.Rect(right_rect.x + 26, ty, 26, 26)
        pygame.draw.rect(surface, CARD_COLOR, badge, border_radius=8)
        ns = fonts["small_bold"].render(num, True, accent_rgb)
        surface.blit(ns, (badge.centerx - ns.get_width() // 2, badge.centery - ns.get_height() // 2))
        surface.blit(fonts["small_bold"].render(title, True, WHITE), (right_rect.x + 64, ty - 2))
        surface.blit(fonts["small"].render(desc, True, TEXT_SOFT), (right_rect.x + 64, ty + 16))

    return {"brand": brand_rect, "back": back_rect}


# Draws the Player Name popup over the current screen
def draw_name_modal(surface, width, height, fonts, accent_rgb, accent_hover, name_box, error_text, difficulty, map_name, mouse_pos):
    dim = pygame.Surface((width, height), pygame.SRCALPHA)
    dim.fill((8, 8, 8, 190))
    surface.blit(dim, (0, 0))

    modal = pygame.Rect(width // 2 - 240, height // 2 - 160, 480, 320)
    draw_card(surface, modal, accent_rgb, top_bar=True)

    surface.blit(fonts["eyebrow"].render("BEFORE YOU SLITHER", True, accent_rgb), (modal.x + 32, modal.y + 28))
    h1 = fonts["heading"].render("Enter your ", True, WHITE)
    h2 = fonts["heading"].render("name", True, accent_rgb)
    surface.blit(h1, (modal.x + 32, modal.y + 52))
    surface.blit(h2, (modal.x + 32 + h1.get_width(), modal.y + 52))

    info = f"Your name and score will be queued for the leaderboard ({difficulty} - {map_name})."
    draw_wrapped_text(surface, info, fonts["small"], TEXT_SOFT, modal.x + 32, modal.y + 106, modal.width - 64)

    surface.blit(fonts["eyebrow"].render("PLAYER NAME", True, TEXT_MUTED), (modal.x + 32, modal.y + 156))
    input_rect = pygame.Rect(modal.x + 32, modal.y + 178, modal.width - 64, 48)
    border_col = accent_rgb
    if error_text:
        border_col = DANGER
    name_box.draw(surface, input_rect, fonts["body"], "", border_col, accent_rgb, radius=24, pad_x=20)

    if error_text:
        surface.blit(fonts["small"].render(error_text, True, DANGER), (modal.x + 36, input_rect.bottom + 6))

    start_rect = pygame.Rect(modal.x + 32, modal.bottom - 70, 260, 48)
    cancel_rect = pygame.Rect(modal.x + 308, modal.bottom - 70, 140, 48)
    draw_button(surface, start_rect, "Start Game", fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=True, arrow="right")
    draw_button(surface, cancel_rect, "Cancel", fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=False)

    return {"start": start_rect, "cancel": cancel_rect, "name_input": input_rect}


# Draws the Full-Screen Gameplay Screen
def draw_game_screen(surface, width, height, fonts, accent_rgb, logo_small, board_state, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, pause_rect = draw_header(
        surface,
        width,
        logo_small,
        fonts,
        accent_rgb,
        center_content=(board_state["score"], board_state["lives"]),
        right_button="Pause",
        mouse_pos=mouse_pos,
    )

    area_top = 88
    area_h = height - area_top - 22
    board_size = min(width - 60, area_h)
    board_rect = pygame.Rect((width - board_size) // 2, area_top + (area_h - board_size) // 2, board_size, board_size)
    draw_board(surface, board_rect, board_state, accent_rgb)

    return {"brand": brand_rect, "pause": pause_rect}


# Draws the Pause Screen over the frozen board
def draw_pause_screen(surface, width, height, fonts, accent_rgb, accent_hover, logo_small, board_state, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    board_size = min(width - 200, height - 120)
    board_rect = pygame.Rect((width - board_size) // 2, 72 + (height - 72 - board_size) // 2, board_size, board_size)
    draw_board(surface, board_rect, board_state, accent_rgb)

    overlay = pygame.Surface((width, height - 72), pygame.SRCALPHA)
    overlay.fill((10, 10, 10, 195))
    surface.blit(overlay, (0, 72))

    panel = pygame.Rect(width // 2 - 210, height // 2 - 200, 420, 410)
    draw_card(surface, panel, accent_rgb, top_bar=True)

    surface.blit(fonts["eyebrow"].render("GAME PAUSED", True, accent_rgb), (panel.x + 30, panel.y + 26))
    surface.blit(fonts["heading"].render("Take a break", True, WHITE), (panel.x + 30, panel.y + 48))

    buttons = {"brand": brand_rect}
    items = [
        ("resume", "Resume", True, "right"),
        ("restart", "Restart", False, "left"),
        ("menu", "Main Menu", False, "right"),
        ("exit", "Exit", False, "up-right"),
    ]
    for i, (key, label, primary, arrow) in enumerate(items):
        rect = pygame.Rect(panel.x + 30, panel.y + 118 + i * 66, panel.width - 60, 54)
        draw_button(surface, rect, label, fonts["body_bold"], mouse_pos, accent_rgb, accent_hover, primary=primary, arrow=arrow, align_left=True)
        buttons[key] = rect

    return buttons


# Draws the 5-second confetti and slithering snake High Score screen
def draw_high_score_screen(surface, width, height, fonts, accent_rgb, accent_hover, player_name, score, confetti, elapsed, mouse_pos):
    surface.fill(BG_COLOR)

    # Soft center glow
    glow = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.circle(glow, (accent_rgb[0], accent_rgb[1], accent_rgb[2], 42), (width // 2, height // 2), 340)
    surface.blit(glow, (0, 0))

    # Falling confetti pieces
    for piece in confetti:
        px = (piece["x"] + math.sin(elapsed * piece["speed"] + piece["phase"]) * piece["drift"]) % width
        py = (piece["y"] + elapsed * piece["fall"]) % (height + 40) - 20
        pygame.draw.rect(surface, piece["color"], (int(px), int(py), piece["w"], piece["h"]), border_radius=2)

    # Center text
    label = fonts["eyebrow"].render("RECORD BROKEN", True, accent_rgb)
    surface.blit(label, (width // 2 - label.get_width() // 2, 128))

    t1 = fonts["title"].render("New High ", True, WHITE)
    t2 = fonts["title"].render("Score!", True, accent_rgb)
    total_w = t1.get_width() + t2.get_width()
    surface.blit(t1, (width // 2 - total_w // 2, 160))
    surface.blit(t2, (width // 2 - total_w // 2 + t1.get_width(), 160))

    p_text = fonts["lead"].render(f"Way to go, {player_name}!", True, TEXT_SOFT)
    surface.blit(p_text, (width // 2 - p_text.get_width() // 2, 238))

    score_surf = fonts["big_score"].render(str(score), True, accent_rgb)
    surface.blit(score_surf, (width // 2 - score_surf.get_width() // 2, 276))

    # Countdown progress bar
    bar_bg = pygame.Rect(width // 2 - 170, 412, 340, 8)
    pygame.draw.rect(surface, (42, 42, 42), bar_bg, border_radius=4)
    remain = max(0.0, 1.0 - elapsed / 5.0)
    bar_fill = pygame.Rect(bar_bg.x, bar_bg.y, int(bar_bg.width * remain), 8)
    if bar_fill.width > 0:
        pygame.draw.rect(surface, accent_rgb, bar_fill, border_radius=4)

    skip_rect = pygame.Rect(width // 2 - 100, 444, 200, 52)
    draw_button(surface, skip_rect, "Skip", fonts["body_bold"], mouse_pos, accent_rgb, accent_hover, primary=True, arrow="right")

    # Animated snake slithering across the bottom
    track_y = height - 92
    lead_x = ((elapsed * 260) % (width + 320)) - 160
    for idx in range(8):
        sx = int(lead_x - (7 - idx) * 34)
        sy = int(track_y + math.sin(elapsed * 8.0 - idx * 0.7) * 14)
        is_head = idx == 7
        size = 28
        radius = 9
        if is_head:
            size = 34
            radius = 12
        seg_rect = pygame.Rect(sx - size // 2, sy - size // 2, size, size)
        pygame.draw.rect(surface, accent_rgb, seg_rect, border_radius=radius)
        if is_head:
            pygame.draw.circle(surface, (17, 17, 17), (seg_rect.right - 9, seg_rect.y + 10), 3)
            pygame.draw.circle(surface, (17, 17, 17), (seg_rect.right - 9, seg_rect.bottom - 10), 3)

    return {"skip": skip_rect}


# Draws the Game Over Screen
def draw_game_over_screen(surface, width, height, fonts, accent_rgb, accent_hover, logo_small, summary, player_name, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    h1 = fonts["title"].render("Game ", True, WHITE)
    h2 = fonts["title"].render("Over", True, accent_rgb)
    total_w = h1.get_width() + h2.get_width()
    surface.blit(h1, (width // 2 - total_w // 2, 130))
    surface.blit(h2, (width // 2 - total_w // 2 + h1.get_width(), 130))

    sub = fonts["lead"].render("Nice run! Check your score below and jump right back in to beat it.", True, TEXT_SOFT)
    surface.blit(sub, (width // 2 - sub.get_width() // 2, 208))

    score_surf = fonts["big_score"].render(str(summary["score"]), True, WHITE)
    surface.blit(score_surf, (width // 2 - score_surf.get_width() // 2, 248))

    if summary["new_high_score"]:
        chip_text = f"New High Score ({player_name})"
        chip_col = GOLD
    else:
        chip_text = f"{summary['difficulty']}  |  {summary['map']}"
        chip_col = accent_rgb
    chip_w = max(240, fonts["small_bold"].size(chip_text)[0] + 40)
    chip_rect = pygame.Rect(width // 2 - chip_w // 2, 376, chip_w, 36)
    pygame.draw.rect(surface, PANEL_COLOR, chip_rect, border_radius=18)
    pygame.draw.rect(surface, chip_col, chip_rect, width=1, border_radius=18)
    cs = fonts["small_bold"].render(chip_text, True, chip_col)
    surface.blit(cs, (chip_rect.centerx - cs.get_width() // 2, chip_rect.centery - cs.get_height() // 2))

    # Three result cards
    stats = [
        ("FINAL SCORE", str(summary["score"])),
        ("BEST SCORE", str(summary["high_score"])),
        ("RESULT", summary["result_message"]),
    ]
    card_w = 210
    gap = 20
    start_x = width // 2 - (card_w * 3 + gap * 2) // 2
    for i, (lbl, val) in enumerate(stats):
        rect = pygame.Rect(start_x + i * (card_w + gap), 446, card_w, 108)
        draw_card(surface, rect)
        ls = fonts["eyebrow"].render(lbl, True, TEXT_MUTED)
        surface.blit(ls, (rect.centerx - ls.get_width() // 2, rect.y + 22))
        val_font = fonts["heading"]
        if i == 2:
            val_font = fonts["body_bold"]
        val_color = WHITE
        if i == 0:
            val_color = accent_rgb
        vs = val_font.render(val, True, val_color)
        surface.blit(vs, (rect.centerx - vs.get_width() // 2, rect.y + 52))

    again_rect = pygame.Rect(width // 2 - 220, 594, 210, 56)
    menu_rect = pygame.Rect(width // 2 + 10, 594, 210, 56)
    draw_button(surface, again_rect, "Play Again", fonts["body_bold"], mouse_pos, accent_rgb, accent_hover, primary=True)
    draw_button(surface, menu_rect, "Main Menu", fonts["body_bold"], mouse_pos, accent_rgb, accent_hover, primary=False)

    return {"brand": brand_rect, "play_again": again_rect, "menu": menu_rect}


# Draws the Leaderboard Screen with filters
def draw_leaderboard_screen(surface, width, height, fonts, accent_rgb, accent_hover, logo_small, entries, show_filters, diff_filter, map_filter, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    left_x = 80
    back_rect = pygame.Rect(left_x, 96, 220, 34)
    draw_snake_arrow(surface, left_x + 12, back_rect.centery, "left", accent_rgb, BG_COLOR, 18)
    surface.blit(fonts["small_bold"].render("Back to Main Menu", True, TEXT_SOFT), (left_x + 30, back_rect.centery - 9))

    surface.blit(fonts["eyebrow"].render("TOP 10 SAVED SCORES", True, accent_rgb), (left_x, 140))
    h1 = fonts["heading"].render("Leaderboard ", True, WHITE)
    h2 = fonts["heading"].render("Top 10", True, accent_rgb)
    surface.blit(h1, (left_x, 162))
    surface.blit(h2, (left_x + h1.get_width(), 162))

    filter_btn = pygame.Rect(width - 230, 154, 150, 48)
    filter_label = "Filter"
    if show_filters:
        filter_label = "Hide Filters"
    draw_button(surface, filter_btn, filter_label, fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=not show_filters)

    buttons = {"brand": brand_rect, "back": back_rect, "toggle_filter": filter_btn}
    table_top = 232

    if show_filters:
        fcard = pygame.Rect(left_x, 220, width - 160, 82)
        draw_card(surface, fcard)
        surface.blit(fonts["eyebrow"].render("DIFFICULTY", True, TEXT_MUTED), (fcard.x + 22, fcard.y + 12))
        dx = fcard.x + 22
        for diff in ["All"] + DIFFICULTIES:
            rect = pygame.Rect(dx, fcard.y + 34, 90, 34)
            draw_chip(surface, rect, diff, fonts["small_bold"], diff_filter == diff, mouse_pos, accent_rgb)
            buttons["diff_" + diff] = rect
            dx = dx + 100

        surface.blit(fonts["eyebrow"].render("MAP", True, TEXT_MUTED), (fcard.x + 480, fcard.y + 12))
        mx = fcard.x + 480
        for map_name in ["All"] + MAPS:
            w = 90
            if map_name == "Neo Grid":
                w = 108
            rect = pygame.Rect(mx, fcard.y + 34, w, 34)
            draw_chip(surface, rect, map_name, fonts["small_bold"], map_filter == map_name, mouse_pos, accent_rgb)
            buttons["map_" + map_name] = rect
            mx = mx + w + 10

        table_top = 318

    table_rect = pygame.Rect(left_x, table_top, width - 160, height - table_top - 32)
    draw_card(surface, table_rect)

    cols = [
        ("RANK", 36),
        ("NAME", 136),
        ("SCORE", 390),
        ("DIFFICULTY", 530),
        ("MAP", 700),
        ("DATE", 890),
    ]
    for title, cx in cols:
        surface.blit(fonts["eyebrow"].render(title, True, TEXT_MUTED), (table_rect.x + cx, table_rect.y + 18))

    pygame.draw.line(surface, LINE_COLOR, (table_rect.x + 20, table_rect.y + 42), (table_rect.right - 20, table_rect.y + 42), 1)

    if len(entries) == 0:
        empty = fonts["body"].render("No scores match the selected filters.", True, TEXT_MUTED)
        surface.blit(empty, (table_rect.centerx - empty.get_width() // 2, table_rect.y + 90))
    else:
        row_h = min(40, (table_rect.height - 56) // max(1, len(entries)))
        for idx, entry in enumerate(entries):
            ry = table_rect.y + 48 + idx * row_h
            if idx == 0:
                hl = pygame.Rect(table_rect.x + 12, ry, table_rect.width - 24, row_h - 2)
                pygame.draw.rect(surface, (accent_rgb[0] // 8 + 16, accent_rgb[1] // 8 + 16, accent_rgb[2] // 8 + 16), hl, border_radius=10)
            row_col = WHITE
            if idx == 0:
                row_col = accent_rgb
            values = [
                str(idx + 1).zfill(2),
                entry["player_name"],
                str(entry["score"]),
                entry["difficulty"],
                entry["map"],
                entry["date"],
            ]
            for c_idx, (_, cx) in enumerate(cols):
                val_col = TEXT_SOFT
                if c_idx == 0 or c_idx == 2:
                    val_col = row_col
                cell_font = fonts["small"]
                if c_idx == 0 or c_idx == 1 or c_idx == 2:
                    cell_font = fonts["small_bold"]
                surface.blit(cell_font.render(values[c_idx], True, val_col), (table_rect.x + cx, ry + 8))

    return buttons


# Draws the Settings Screen with live preview board
def draw_settings_screen(surface, width, height, fonts, draft, name_box, accent_rgb, accent_hover, logo_small, mouse_pos):
    surface.fill(BG_COLOR)
    brand_rect, _ = draw_header(surface, width, logo_small, fonts, accent_rgb)

    left_x = 76
    back_rect = pygame.Rect(left_x, 96, 220, 34)
    draw_snake_arrow(surface, left_x + 12, back_rect.centery, "left", accent_rgb, BG_COLOR, 18)
    surface.blit(fonts["small_bold"].render("Back to Main Menu", True, TEXT_SOFT), (left_x + 30, back_rect.centery - 9))

    surface.blit(fonts["eyebrow"].render("CUSTOMIZE EXPERIENCE", True, accent_rgb), (left_x, 140))
    h1 = fonts["heading"].render("Game ", True, WHITE)
    h2 = fonts["heading"].render("Settings", True, accent_rgb)
    surface.blit(h1, (left_x, 162))
    surface.blit(h2, (left_x + h1.get_width(), 162))

    draw_wrapped_text(
        surface,
        "Tune your sound, pick your difficulty and arena, and choose the snake colour that fits your style.",
        fonts["body"],
        TEXT_SOFT,
        left_x,
        218,
        460,
    )

    # Preview board card
    p_card = pygame.Rect(left_x, 294, 390, 410)
    draw_card(surface, p_card)
    pygame.draw.rect(surface, accent_rgb, p_card, width=2, border_radius=18)
    p_board = pygame.Rect(p_card.x + 20, p_card.y + 20, 350, 340)
    draw_board(surface, p_board, build_preview_board(draft["map"]), accent_rgb)

    sound_label = "MUTED"
    if draft["sound_enabled"]:
        sound_label = "SOUND ON"
    surface.blit(fonts["eyebrow"].render(draft["map"].upper(), True, TEXT_SOFT), (p_card.x + 22, p_card.bottom - 32))
    mid = fonts["eyebrow"].render(draft["difficulty"].upper(), True, accent_rgb)
    surface.blit(mid, (p_card.centerx - mid.get_width() // 2, p_card.bottom - 32))
    sr = fonts["eyebrow"].render(sound_label, True, TEXT_SOFT)
    surface.blit(sr, (p_card.right - sr.get_width() - 22, p_card.bottom - 32))

    # Right settings card
    s_card = pygame.Rect(width - 620, 108, 544, height - 140)
    draw_card(surface, s_card, accent_rgb, top_bar=True)

    buttons = {"brand": brand_rect, "back": back_rect}
    ry = s_card.y + 32

    # Sound toggle
    pygame.draw.circle(surface, accent_rgb, (s_card.x + 34, ry + 12), 5)
    surface.blit(fonts["body_bold"].render("Sound", True, WHITE), (s_card.x + 48, ry))
    surface.blit(fonts["small"].render("Turn music and sound effects on or off", True, TEXT_MUTED), (s_card.x + 48, ry + 24))
    toggle_rect = pygame.Rect(s_card.right - 96, ry + 6, 64, 34)
    if draft["sound_enabled"]:
        track_color = accent_rgb
        knob_x = toggle_rect.right - 17
        knob_color = (17, 17, 17)
    else:
        track_color = (58, 58, 58)
        knob_x = toggle_rect.x + 17
        knob_color = WHITE
    pygame.draw.rect(surface, track_color, toggle_rect, border_radius=17)
    pygame.draw.circle(surface, knob_color, (knob_x, toggle_rect.centery), 12)
    buttons["toggle_sound"] = toggle_rect

    ry = ry + 84
    pygame.draw.line(surface, LINE_COLOR, (s_card.x + 28, ry - 14), (s_card.right - 28, ry - 14), 1)

    # Difficulty chips
    pygame.draw.circle(surface, accent_rgb, (s_card.x + 34, ry + 12), 5)
    surface.blit(fonts["body_bold"].render("Difficulty", True, WHITE), (s_card.x + 48, ry))
    dx = s_card.x + 48
    for diff in DIFFICULTIES:
        rect = pygame.Rect(dx, ry + 34, 118, 38)
        draw_chip(surface, rect, diff, fonts["small_bold"], draft["difficulty"] == diff, mouse_pos, accent_rgb)
        buttons["diff_" + diff] = rect
        dx = dx + 130

    ry = ry + 100
    pygame.draw.line(surface, LINE_COLOR, (s_card.x + 28, ry - 14), (s_card.right - 28, ry - 14), 1)

    # Map chips
    pygame.draw.circle(surface, accent_rgb, (s_card.x + 34, ry + 12), 5)
    surface.blit(fonts["body_bold"].render("Map", True, WHITE), (s_card.x + 48, ry))
    mx = s_card.x + 48
    for map_name in MAPS:
        rect = pygame.Rect(mx, ry + 34, 118, 38)
        draw_chip(surface, rect, map_name, fonts["small_bold"], draft["map"] == map_name, mouse_pos, accent_rgb)
        buttons["map_" + map_name] = rect
        mx = mx + 130

    ry = ry + 100
    pygame.draw.line(surface, LINE_COLOR, (s_card.x + 28, ry - 14), (s_card.right - 28, ry - 14), 1)

    # Snake Colour swatches
    pygame.draw.circle(surface, accent_rgb, (s_card.x + 34, ry + 12), 5)
    surface.blit(fonts["body_bold"].render("Snake Colour", True, WHITE), (s_card.x + 48, ry))
    sx = s_card.x + 48
    for swatch in SNAKE_COLORS:
        rect = pygame.Rect(sx, ry + 34, 46, 46)
        pygame.draw.rect(surface, swatch["rgb"], rect, border_radius=14)
        if draft["snake_color"] == swatch["value"]:
            pygame.draw.rect(surface, WHITE, rect.inflate(6, 6), width=2, border_radius=16)
            pygame.draw.circle(surface, (17, 17, 17), (rect.x + 15, rect.y + 16), 4)
            pygame.draw.circle(surface, (17, 17, 17), (rect.right - 15, rect.y + 16), 4)
        buttons["color_" + swatch["value"]] = rect
        sx = sx + 64

    ry = ry + 106
    pygame.draw.line(surface, LINE_COLOR, (s_card.x + 28, ry - 14), (s_card.right - 28, ry - 14), 1)

    # Player Name input
    pygame.draw.circle(surface, accent_rgb, (s_card.x + 34, ry + 12), 5)
    surface.blit(fonts["body_bold"].render("Player Name", True, WHITE), (s_card.x + 48, ry))
    name_rect = pygame.Rect(s_card.x + 48, ry + 34, s_card.width - 84, 44)
    name_box.draw(surface, name_rect, fonts["body"], "Player", accent_rgb, accent_rgb, radius=14, pad_x=16)
    buttons["name_input"] = name_rect

    # Save / Cancel buttons
    save_rect = pygame.Rect(s_card.x + 48, s_card.bottom - 72, 230, 50)
    cancel_rect = pygame.Rect(s_card.x + 294, s_card.bottom - 72, 180, 50)
    draw_button(surface, save_rect, "Save Settings", fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=True)
    draw_button(surface, cancel_rect, "Cancel", fonts["small_bold"], mouse_pos, accent_rgb, accent_hover, primary=False)
    buttons["save"] = save_rect
    buttons["cancel"] = cancel_rect

    return buttons
