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
        if hovered:
            fill = accent_hover
            border = accent_hover
        else:
            fill = accent_rgb
            border = accent_rgb
        stripe = (255, 255, 255, 36)
        text_color = (17, 17, 17)
        eye_color = accent_rgb
    else:
        if hovered:
            fill = (38, 38, 38)
            border = accent_rgb
        else:
            fill = CARD_COLOR
            border = LINE_COLOR
        stripe = (accent_rgb[0], accent_rgb[1], accent_rgb[2], 24)
        text_color = WHITE
        eye_color = (17, 17, 17)

    draw_striped_pill(surface, rect, fill, stripe, border, border_width=2)

    if align_left:
        # Small dot next to menu label
        pip_x = rect.x + 24
        pip_y = rect.centery
        if primary:
            pip_color = (17, 17, 17)
        else:
            pip_color = accent_rgb
        pygame.draw.circle(surface, pip_color, (pip_x, pip_y), 5)
        label = font.render(text, True, text_color)
        surface.blit(label, (pip_x + 16, rect.centery - label.get_height() // 2))
    else:
        label = font.render(text, True, text_color)
        offset = 0
        if arrow:
            offset = 10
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
        if hovered:
            fill = (36, 36, 36)
            border = accent_rgb
        else:
            fill = PANEL_COLOR
            border = LINE_COLOR
        text_color = WHITE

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


# Draws the live 20x20 game board with grid, obstacles, food and snake
def draw_board(surface, rect, state, snake_rgb):
    cols = state["cols"]
    rows = state["rows"]
    cell_w = rect.width / cols
    cell_h = rect.height / rows

    border_color = (56, 56, 56)
    if state.get("hit_flash"):
        border_color = DANGER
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
        pad = 2
        radius = 6
        if is_head:
            pad = 1
            radius = 8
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

        pygame.draw.rect(surface, color, (sx, sy, sw, sh), border_radius=radius)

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


# Draws a crisp heart shape (filled for active life, outlined for lost life)
def draw_heart(surface, cx, cy, size, filled, color, empty_color):
    r = max(4, int(size * 0.28))
    left_c = (cx - r + 1, cy - r // 2)
    right_c = (cx + r - 1, cy - r // 2)
    bottom = (cx, cy + int(size * 0.45))

    if filled:
        pygame.draw.circle(surface, color, left_c, r)
        pygame.draw.circle(surface, color, right_c, r)
        points = [
            (cx - int(size * 0.50), cy - r // 4),
            (cx + int(size * 0.50), cy - r // 4),
            bottom,
        ]
        pygame.draw.polygon(surface, color, points)
    else:
        outline = [
            bottom,
            (cx - int(size * 0.48), cy - r // 4),
            (cx - int(size * 0.44), cy - r),
            (cx - r // 2, cy - int(r * 1.35)),
            (cx, cy - r // 3),
            (cx + r // 2, cy - int(r * 1.35)),
            (cx + int(size * 0.44), cy - r),
            (cx + int(size * 0.48), cy - r // 4),
        ]
        pygame.draw.polygon(surface, empty_color, outline, width=2)


# Editable text box with cursor, mouse click/drag highlight, and copy/paste
class TextInput:
    def __init__(self, text="", max_length=18):
        self.text = text[:max_length]
        self.max_length = max_length
        self.cursor = len(self.text)
        self.select_anchor = None
        self.focused = False
        self.dragging = False
        self.last_click_time = 0.0
        self.last_rect = pygame.Rect(0, 0, 0, 0)
        self.text_x = 0

    def set_text(self, text, select_all=False):
        self.text = str(text)[: self.max_length]
        self.cursor = len(self.text)
        if select_all and len(self.text) > 0:
            self.select_anchor = 0
        else:
            self.select_anchor = None
        self.dragging = False

    def get_selection(self):
        if self.select_anchor is None or self.select_anchor == self.cursor:
            return None, None
        start = min(self.select_anchor, self.cursor)
        end = max(self.select_anchor, self.cursor)
        return start, end

    def select_all(self):
        self.select_anchor = 0
        self.cursor = len(self.text)

    def delete_selection(self):
        start, end = self.get_selection()
        if start is None:
            return False
        self.text = self.text[:start] + self.text[end:]
        self.cursor = start
        self.select_anchor = None
        return True

    def index_from_x(self, mouse_x, font):
        rel_x = mouse_x - self.text_x
        if rel_x <= 0:
            return 0
        best = len(self.text)
        for i in range(len(self.text) + 1):
            width = font.size(self.text[:i])[0]
            if width >= rel_x:
                if i > 0:
                    prev_width = font.size(self.text[: i - 1])[0]
                    if rel_x - prev_width < width - rel_x:
                        return i - 1
                return i
        return best

    def handle_mouse_down(self, pos, font):
        if not self.last_rect.collidepoint(pos):
            self.focused = False
            self.dragging = False
            self.select_anchor = None
            return False

        now = time.time()
        self.focused = True
        idx = self.index_from_x(pos[0], font)

        # Double-click highlights the whole name
        if now - self.last_click_time < 0.35:
            self.select_all()
            self.dragging = False
        else:
            self.cursor = idx
            self.select_anchor = idx
            self.dragging = True

        self.last_click_time = now
        return True

    def handle_mouse_drag(self, pos, font):
        if self.dragging and self.focused:
            self.cursor = self.index_from_x(pos[0], font)

    def handle_mouse_up(self):
        self.dragging = False
        if self.select_anchor == self.cursor:
            self.select_anchor = None

    def copy_selection(self):
        start, end = self.get_selection()
        if start is None:
            return
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            pygame.scrap.put(pygame.SCRAP_TEXT, self.text[start:end].encode("utf-8"))
        except Exception:
            pass

    def paste_clipboard(self):
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if not raw:
                return False
            raw_text = raw.decode("utf-8", errors="ignore").replace("\x00", "")
            pasted = ""
            for ch in raw_text:
                if ch.isprintable():
                    pasted = pasted + ch
            if pasted == "":
                return False
            self.delete_selection()
            space_left = self.max_length - len(self.text)
            if space_left <= 0:
                return False
            chunk = pasted[:space_left]
            self.text = self.text[: self.cursor] + chunk + self.text[self.cursor :]
            self.cursor = self.cursor + len(chunk)
            return True
        except Exception:
            return False

    def handle_key(self, event):
        mods = pygame.key.get_mods()
        ctrl = bool(mods & (pygame.KMOD_CTRL | pygame.KMOD_META))
        shift = bool(mods & pygame.KMOD_SHIFT)

        # Ctrl+A highlights all text
        if ctrl and event.key == pygame.K_a:
            self.select_all()
            return True
        if ctrl and event.key == pygame.K_c:
            self.copy_selection()
            return True
        if ctrl and event.key == pygame.K_x:
            self.copy_selection()
            return self.delete_selection()
        if ctrl and event.key == pygame.K_v:
            return self.paste_clipboard()

        if event.key == pygame.K_LEFT:
            if shift:
                if self.select_anchor is None:
                    self.select_anchor = self.cursor
                if self.cursor > 0:
                    self.cursor = self.cursor - 1
            else:
                start, _ = self.get_selection()
                if start is not None:
                    self.cursor = start
                elif self.cursor > 0:
                    self.cursor = self.cursor - 1
                self.select_anchor = None
            return True

        if event.key == pygame.K_RIGHT:
            if shift:
                if self.select_anchor is None:
                    self.select_anchor = self.cursor
                if self.cursor < len(self.text):
                    self.cursor = self.cursor + 1
            else:
                _, end = self.get_selection()
                if end is not None:
                    self.cursor = end
                elif self.cursor < len(self.text):
                    self.cursor = self.cursor + 1
                self.select_anchor = None
            return True

        if event.key == pygame.K_HOME:
            if shift:
                if self.select_anchor is None:
                    self.select_anchor = self.cursor
            else:
                self.select_anchor = None
            self.cursor = 0
            return True

        if event.key == pygame.K_END:
            if shift:
                if self.select_anchor is None:
                    self.select_anchor = self.cursor
            else:
                self.select_anchor = None
            self.cursor = len(self.text)
            return True

        if event.key == pygame.K_BACKSPACE:
            if self.delete_selection():
                return True
            if self.cursor > 0:
                self.text = self.text[: self.cursor - 1] + self.text[self.cursor :]
                self.cursor = self.cursor - 1
                return True
            return False

        if event.key == pygame.K_DELETE:
            if self.delete_selection():
                return True
            if self.cursor < len(self.text):
                self.text = self.text[: self.cursor] + self.text[self.cursor + 1 :]
                return True
            return False

        if not ctrl and event.unicode and event.unicode.isprintable():
            self.delete_selection()
            if len(self.text) < self.max_length:
                self.text = self.text[: self.cursor] + event.unicode + self.text[self.cursor :]
                self.cursor = self.cursor + 1
                return True

        return False

    def draw(self, surface, rect, font, placeholder, border_color, accent_rgb, radius=24, pad_x=20):
        self.last_rect = rect
        self.text_x = rect.x + pad_x

        border_width = 1
        if self.focused:
            border_width = 2
        pygame.draw.rect(surface, (20, 20, 20), rect, border_radius=radius)
        pygame.draw.rect(surface, border_color, rect, width=border_width, border_radius=radius)

        text_y = rect.centery - font.get_height() // 2

        if self.text == "" and not self.focused:
            if placeholder != "":
                p_surf = font.render(placeholder, True, TEXT_MUTED)
                surface.blit(p_surf, (self.text_x, text_y))
            return

        if self.text == "" and placeholder != "":
            p_surf = font.render(placeholder, True, (110, 110, 110))
            surface.blit(p_surf, (self.text_x, text_y))

        # Highlight background behind selected text
        start, end = self.get_selection()
        if start is not None and end is not None:
            sx = self.text_x + font.size(self.text[:start])[0]
            ex = self.text_x + font.size(self.text[:end])[0]
            hl_rect = pygame.Rect(sx, rect.y + 8, max(2, ex - sx), rect.height - 16)
            hl_surface = pygame.Surface((hl_rect.width, hl_rect.height), pygame.SRCALPHA)
            hl_surface.fill((accent_rgb[0], accent_rgb[1], accent_rgb[2], 125))
            surface.blit(hl_surface, (hl_rect.x, hl_rect.y))

        if self.text != "":
            t_surf = font.render(self.text, True, WHITE)
            surface.blit(t_surf, (self.text_x, text_y))

        # Blinking caret when active
        if self.focused and int(time.time() * 2) % 2 == 0:
            caret_x = self.text_x + font.size(self.text[: self.cursor])[0]
            caret_x = min(caret_x, rect.right - pad_x)
            pygame.draw.line(surface, accent_rgb, (caret_x, rect.y + 10), (caret_x, rect.bottom - 10), 2)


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
        score_box = pygame.Rect(width // 2 - 165, 14, 134, 44)
        lives_box = pygame.Rect(width // 2 - 17, 14, 178, 44)

        # Score pill
        pygame.draw.rect(surface, PANEL_COLOR, score_box, border_radius=22)
        pygame.draw.rect(surface, LINE_COLOR, score_box, width=1, border_radius=22)
        s_lbl = fonts["eyebrow"].render("SCORE", True, TEXT_MUTED)
        s_val = fonts["body_bold"].render(str(score), True, accent_rgb)
        surface.blit(s_lbl, (score_box.x + 18, score_box.centery - s_lbl.get_height() // 2))
        surface.blit(s_val, (score_box.right - s_val.get_width() - 18, score_box.centery - s_val.get_height() // 2))

        # Lives pill with 3 heart icons
        pygame.draw.rect(surface, PANEL_COLOR, lives_box, border_radius=22)
        pygame.draw.rect(surface, LINE_COLOR, lives_box, width=1, border_radius=22)
        l_lbl = fonts["eyebrow"].render("LIVES", True, TEXT_MUTED)
        surface.blit(l_lbl, (lives_box.x + 18, lives_box.centery - l_lbl.get_height() // 2))

        max_lives = 3
        heart_start_x = lives_box.x + 86
        for i in range(max_lives):
            hx = heart_start_x + i * 30
            hy = lives_box.centery
            draw_heart(surface, hx, hy, 22, i < lives, DANGER, (90, 90, 90))

    pause_rect = None
    if right_button is not None:
        pause_rect = pygame.Rect(width - 160, 14, 132, 44)
        draw_button(surface, pause_rect, right_button, fonts["small_bold"], mouse_pos, accent_rgb, accent_rgb, primary=False)

    return brand_rect, pause_rect
