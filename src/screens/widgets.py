import math
import time
import pygame

from src.data.game_data import (
    BG_COLOR,
    CARD_COLOR,
    DANGER,
    GRID_LINE_COLOR,
    LINE_COLOR,
    OBSTACLE_COLOR,
    PANEL_COLOR,
    SUCCESS,
    TEXT_MUTED,
    WHITE,
)
from src.game.snake import DOWN, LEFT, RIGHT, UP


# Loads a nice system font or falls back to Pygame default
def load_font(size, bold=False):
    preferred = ["segoeui", "arial", "helvetica", "dejavusans"]
    matched = pygame.font.match_font(preferred, bold=bold)
    if matched:
        return pygame.font.Font(matched, size)
    return pygame.font.SysFont(None, size, bold=bold)


# Draws a rounded rectangle with diagonal scale stripes inside
def draw_striped_pill(surface, rect, fill_color, stripe_color, border_color=None, border_width=2, radius=None):
    if radius is None:
        radius = rect.height // 2

    pill = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(pill, fill_color, (0, 0, rect.width, rect.height), border_radius=radius)

    # Diagonal stripes clipped to the pill shape
    stripe_layer = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    step = 18
    for x in range(-rect.height, rect.width + rect.height, step):
        start = (x, rect.height)
        end = (x + rect.height, 0)
        pygame.draw.line(stripe_layer, stripe_color, start, end, 4)

    mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, rect.width, rect.height), border_radius=radius)
    stripe_layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pill.blit(stripe_layer, (0, 0))

    if border_color is not None and border_width > 0:
        pygame.draw.rect(pill, border_color, (0, 0, rect.width, rect.height), width=border_width, border_radius=radius)

    surface.blit(pill, (rect.x, rect.y))


# Draws a small snake arrow icon pointing right, left, up, down, or up-right
def draw_snake_arrow(surface, center_x, center_y, direction, color, eye_color, size=22):
    half = size // 2
    if direction == "right":
        points = [
            (center_x - half, center_y + 2),
            (center_x - half // 3, center_y - 3),
            (center_x + half // 4, center_y + 2),
            (center_x + half - 4, center_y),
        ]
        head = (center_x + half - 3, center_y)
        eyes = [(head[0] + 1, head[1] - 2), (head[0] + 1, head[1] + 2)]
    elif direction == "left":
        points = [
            (center_x + half, center_y + 2),
            (center_x + half // 3, center_y - 3),
            (center_x - half // 4, center_y + 2),
            (center_x - half + 4, center_y),
        ]
        head = (center_x - half + 3, center_y)
        eyes = [(head[0] - 1, head[1] - 2), (head[0] - 1, head[1] + 2)]
    elif direction == "up-right":
        points = [
            (center_x - half + 2, center_y + half - 2),
            (center_x - 2, center_y),
            (center_x + half - 3, center_y - half + 3),
        ]
        head = (center_x + half - 3, center_y - half + 3)
        eyes = [(head[0] - 2, head[1] - 1), (head[0] + 2, head[1] + 1)]
    elif direction == "up":
        points = [
            (center_x, center_y + half),
            (center_x - 2, center_y),
            (center_x, center_y - half + 4),
        ]
        head = (center_x, center_y - half + 3)
        eyes = [(head[0] - 2, head[1] - 1), (head[0] + 2, head[1] - 1)]
    else:
        points = [
            (center_x, center_y - half),
            (center_x + 2, center_y),
            (center_x, center_y + half - 4),
        ]
        head = (center_x, center_y + half - 3)
        eyes = [(head[0] - 2, head[1] + 1), (head[0] + 2, head[1] + 1)]

    pygame.draw.lines(surface, color, False, points, 4)
    pygame.draw.circle(surface, color, head, 5)
    for eye in eyes:
        pygame.draw.circle(surface, eye_color, eye, 1)


# Draws a clickable curved pill button and returns its rect
def draw_button(
    surface,
    rect,
    text,
    font,
    mouse_pos,
    accent_rgb,
    accent_hover,
    primary=False,
    arrow=None,
    align_left=False,
):
    hovered = rect.collidepoint(mouse_pos)
    if primary:
        fill = accent_hover if hovered else accent_rgb
        stripe = (255, 255, 255, 36)
        border = accent_hover if hovered else accent_rgb
        text_color = (17, 17, 17)
        eye_color = accent_rgb
    else:
        fill = (38, 38, 38) if hovered else CARD_COLOR
        stripe = (accent_rgb[0], accent_rgb[1], accent_rgb[2], 24)
        border = accent_rgb if hovered else LINE_COLOR
        text_color = WHITE
        eye_color = (17, 17, 17)

    draw_striped_pill(surface, rect, fill, stripe, border, border_width=2)

    if align_left:
        # Small dot next to menu label
        pip_x = rect.x + 24
        pip_y = rect.centery
        pip_color = (17, 17, 17) if primary else accent_rgb
        pygame.draw.circle(surface, pip_color, (pip_x, pip_y), 5)
        label = font.render(text, True, text_color)
        surface.blit(label, (pip_x + 16, rect.centery - label.get_height() // 2))
    else:
        label = font.render(text, True, text_color)
        offset = 10 if arrow else 0
        surface.blit(label, (rect.centerx - label.get_width() // 2 - offset, rect.centery - label.get_height() // 2))

    if arrow is not None:
        arrow_x = rect.right - 28
        draw_snake_arrow(surface, arrow_x, rect.centery, arrow, text_color, eye_color, 20)

    return rect


# Draws a rounded chip button for filters and settings
def draw_chip(surface, rect, text, font, active, mouse_pos, accent_rgb):
    hovered = rect.collidepoint(mouse_pos)
    if active:
        fill = accent_rgb
        text_color = (17, 17, 17)
        border = accent_rgb
    else:
        fill = (36, 36, 36) if hovered else PANEL_COLOR
        text_color = WHITE
        border = accent_rgb if hovered else LINE_COLOR

    pygame.draw.rect(surface, fill, rect, border_radius=rect.height // 2)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=rect.height // 2)
    label = font.render(text, True, text_color)
    surface.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))
    return rect


# Draws a simple rounded card container
def draw_card(surface, rect, accent_rgb=None, top_bar=False):
    pygame.draw.rect(surface, PANEL_COLOR, rect, border_radius=18)
    pygame.draw.rect(surface, LINE_COLOR, rect, width=1, border_radius=18)
    if top_bar and accent_rgb is not None:
        bar_rect = pygame.Rect(rect.x + 12, rect.y, rect.width - 24, 4)
        pygame.draw.rect(surface, accent_rgb, bar_rect, border_radius=2)


# Draws the live 18x18 game board with grid, obstacles, food and snake
def draw_board(surface, rect, state, snake_rgb):
    cols = state["cols"]
    rows = state["rows"]
    cell_w = rect.width / cols
    cell_h = rect.height / rows

    border_color = DANGER if state.get("hit_flash") else (56, 56, 56)
    pygame.draw.rect(surface, (14, 14, 14), rect, border_radius=16)

    # Subtle grid lines
    for c in range(1, cols):
        gx = int(rect.x + c * cell_w)
        pygame.draw.line(surface, GRID_LINE_COLOR, (gx, rect.y + 4), (gx, rect.bottom - 4), 1)
    for r in range(1, rows):
        gy = int(rect.y + r * cell_h)
        pygame.draw.line(surface, GRID_LINE_COLOR, (rect.x + 4, gy), (rect.right - 4, gy), 1)

    # Obstacles
    for obs in state["obstacles"]:
        ox = int(rect.x + obs[0] * cell_w + 2)
        oy = int(rect.y + obs[1] * cell_h + 2)
        ow = int(cell_w - 4)
        oh = int(cell_h - 4)
        pygame.draw.rect(surface, OBSTACLE_COLOR, (ox, oy, ow, oh), border_radius=6)

    # Regular white food (+10)
    fx, fy = state["food"]
    fcx = int(rect.x + (fx + 0.5) * cell_w)
    fcy = int(rect.y + (fy + 0.5) * cell_h)
    radius = max(5, int(min(cell_w, cell_h) * 0.34))
    pygame.draw.circle(surface, WHITE, (fcx, fcy), radius)

    # Green bonus food (+25) with blink near expiry
    if state.get("bonus_food") is not None:
        bx, by = state["bonus_food"]
        progress = state.get("bonus_progress", 1.0)
        visible = True
        if progress < 0.28:
            visible = math.sin(time.time() * 16.0) > -0.2
        if visible:
            bcx = int(rect.x + (bx + 0.5) * cell_w)
            bcy = int(rect.y + (by + 0.5) * cell_h)
            br = max(6, int(min(cell_w, cell_h) * 0.38))
            pygame.draw.circle(surface, SUCCESS, (bcx, bcy), br)

    # Snake segments from tail to head
    segments = state["segments"]
    direction = state["direction"]
    for idx in range(len(segments) - 1, -1, -1):
        seg = segments[idx]
        is_head = idx == 0
        pad = 1 if is_head else 2
        sx = int(rect.x + seg[0] * cell_w + pad)
        sy = int(rect.y + seg[1] * cell_h + pad)
        sw = max(4, int(cell_w - pad * 2))
        sh = max(4, int(cell_h - pad * 2))

        if is_head:
            color = snake_rgb
        else:
            fade = max(0.55, 1.0 - idx * 0.018)
            color = (
                int(BG_COLOR[0] + (snake_rgb[0] - BG_COLOR[0]) * fade),
                int(BG_COLOR[1] + (snake_rgb[1] - BG_COLOR[1]) * fade),
                int(BG_COLOR[2] + (snake_rgb[2] - BG_COLOR[2]) * fade),
            )

        pygame.draw.rect(surface, color, (sx, sy, sw, sh), border_radius=8 if is_head else 6)

        if is_head:
            eye_r = max(2, int(min(sw, sh) * 0.11))
            if direction == LEFT:
                e1 = (sx + int(sw * 0.25), sy + int(sh * 0.30))
                e2 = (sx + int(sw * 0.25), sy + int(sh * 0.70))
            elif direction == UP:
                e1 = (sx + int(sw * 0.30), sy + int(sh * 0.25))
                e2 = (sx + int(sw * 0.70), sy + int(sh * 0.25))
            elif direction == DOWN:
                e1 = (sx + int(sw * 0.30), sy + int(sh * 0.75))
                e2 = (sx + int(sw * 0.70), sy + int(sh * 0.75))
            else:
                e1 = (sx + int(sw * 0.75), sy + int(sh * 0.30))
                e2 = (sx + int(sw * 0.75), sy + int(sh * 0.70))
            pygame.draw.circle(surface, (17, 17, 17), e1, eye_r)
            pygame.draw.circle(surface, (17, 17, 17), e2, eye_r)

    pygame.draw.rect(surface, border_color, rect, width=2, border_radius=16)


# Draws the top brand header shared by screens
def draw_header(surface, width, logo_small, fonts, accent_rgb, center_content=None, right_button=None, mouse_pos=(0, 0)):
    bar_rect = pygame.Rect(0, 0, width, 72)
    pygame.draw.rect(surface, BG_COLOR, bar_rect)
    pygame.draw.line(surface, LINE_COLOR, (0, 72), (width, 72), 1)

    brand_rect = pygame.Rect(28, 12, 220, 48)
    if logo_small is not None:
        surface.blit(logo_small, (28, 16))
        text_x = 76
    else:
        pygame.draw.rect(surface, accent_rgb, (28, 18, 36, 36), border_radius=10)
        text_x = 74

    title = fonts["brand"].render("SNAKE", True, WHITE)
    dot = fonts["brand"].render(".", True, accent_rgb)
    surface.blit(title, (text_x, 22))
    surface.blit(dot, (text_x + title.get_width(), 22))

    if center_content is not None:
        score, lives = center_content
        score_box = pygame.Rect(width // 2 - 140, 14, 130, 44)
        lives_box = pygame.Rect(width // 2 + 10, 14, 130, 44)
        for box, lbl, val, val_color in [
            (score_box, "SCORE", str(score), accent_rgb),
            (lives_box, "LIVES", str(lives), WHITE),
        ]:
            pygame.draw.rect(surface, PANEL_COLOR, box, border_radius=22)
            pygame.draw.rect(surface, LINE_COLOR, box, width=1, border_radius=22)
            l_surf = fonts["eyebrow"].render(lbl, True, TEXT_MUTED)
            v_surf = fonts["body_bold"].render(val, True, val_color)
            surface.blit(l_surf, (box.x + 18, box.centery - l_surf.get_height() // 2))
            surface.blit(v_surf, (box.right - v_surf.get_width() - 18, box.centery - v_surf.get_height() // 2))

    pause_rect = None
    if right_button is not None:
        pause_rect = pygame.Rect(width - 160, 14, 132, 44)
        draw_button(surface, pause_rect, right_button, fonts["small_bold"], mouse_pos, accent_rgb, accent_rgb, primary=False)

    return brand_rect, pause_rect
