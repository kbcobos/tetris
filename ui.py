import pygame
import os
import sys
from settings import *
from lang import t, Lang, TRANSLATIONS


def _load_fonts():
    """Intenta cargar fuente custom, si no usa fallback del sistema."""
    candidates = [
        os.path.join(FONTS_DIR, "emo.ttf"),
        os.path.join(FONTS_DIR, "emo.otf"),
    ]
    custom = None
    for path in candidates:
        if os.path.isfile(path):
            custom = path
            break

    cyrillic_fallbacks = ["dejavusans", "freesans", "liberationsans",
                          "noto", "unifont", "arial"]

    def try_font(name_or_path, size, bold=False):
        try:
            if name_or_path and os.path.isfile(str(name_or_path)):
                return pygame.font.Font(name_or_path, size)
            return pygame.font.SysFont(name_or_path, size, bold=bold)
        except Exception:
            return pygame.font.SysFont("monospace", size, bold=bold)

    if custom:
        return {
            "title":  try_font(custom, 52),
            "big":    try_font(custom, 32),
            "med":    try_font(custom, 22),
            "small":  try_font(custom, 15),
            "tiny":   try_font(custom, 12),
        }

    mono = "monospace"
    return {
        "title":  pygame.font.SysFont(mono, 48, bold=True),
        "big":    pygame.font.SysFont(mono, 30, bold=True),
        "med":    pygame.font.SysFont(mono, 20, bold=True),
        "small":  pygame.font.SysFont(mono, 14),
        "tiny":   pygame.font.SysFont(mono, 12),
    }


FONTS: dict = {}


def init_fonts():
    global FONTS
    FONTS = _load_fonts()


def draw_text(surface, text, font_key, color, cx, cy, anchor="center"):
    font = FONTS.get(font_key, FONTS.get("med"))
    surf = font.render(str(text), True, color)
    rect = surf.get_rect()
    if anchor == "center":
        rect.center = (cx, cy)
    elif anchor == "topleft":
        rect.topleft = (cx, cy)
    elif anchor == "midleft":
        rect.midleft = (cx, cy)
    surface.blit(surf, rect)
    return rect


def draw_overlay(surface, color=None):
    color = color or OVERLAY_COLOR
    overlay = pygame.Surface((COLS * CELL, HEIGHT), pygame.SRCALPHA)
    overlay.fill(color)
    surface.blit(overlay, (0, 0))


def draw_glow_line(surface, x1, y1, x2, y2, color, width=1):
    pygame.draw.line(surface, color, (x1, y1), (x2, y2), width)
    dim = tuple(max(0, v // 3) for v in color[:3])
    pygame.draw.line(surface, dim, (x1-1, y1), (x2-1, y2), 1)
    pygame.draw.line(surface, dim, (x1+1, y1), (x2+1, y2), 1)


class Panel:
    def __init__(self):
        self.x = COLS * CELL

    def draw(self, surface, score, level, lines, next_piece, music_on):
        px = self.x
        rect = pygame.Rect(px, 0, PANEL_W, HEIGHT)
        pygame.draw.rect(surface, PANEL_BG, rect)
        draw_glow_line(surface, px, 0, px, HEIGHT, PANEL_BORDER, 2)

        sections = [
            (t("score"), str(score),   60),
            (t("level"), str(level),  145),
            (t("lines"), str(lines),  230),
        ]
        for label, value, y in sections:
            draw_text(surface, label, "tiny",  COL_GRAY,   px + PANEL_W//2, y - 14, "center")
            draw_text(surface, value, "big",   COL_ACCENT, px + PANEL_W//2, y + 10, "center")
            draw_glow_line(surface, px+16, y+32, px+PANEL_W-16, y+32, PANEL_BORDER)

        ny = 310
        draw_text(surface, t("next"), "tiny", COL_GRAY, px + PANEL_W//2, ny - 14, "center")
        if next_piece:
            next_piece.draw_preview(surface,
                                    cx=px + PANEL_W // 2,
                                    cy=ny + 28)
        draw_glow_line(surface, px+16, ny+68, px+PANEL_W-16, ny+68, PANEL_BORDER)

        ctrl_y = HEIGHT - 168
        controls = [
            t("ctrl_move"), t("ctrl_rotate"), t("ctrl_down"),
            t("ctrl_drop"), t("ctrl_pause"),  t("ctrl_quit"),
        ]
        for i, c in enumerate(controls):
            draw_text(surface, c, "tiny", COL_GRAY,
                      px + 14, ctrl_y + i * 18, "midleft")

        music_label = "♪ ON" if music_on else "♪ OFF"
        music_color = COL_GREEN if music_on else COL_ACCENT2
        draw_text(surface, music_label, "tiny", music_color,
                  px + PANEL_W // 2, HEIGHT - 18, "center")


class MainMenu:
    OPTIONS = ["menu_play", "menu_records", "menu_language", "menu_quit"]

    def __init__(self):
        self.selected = 0
        self._tick = 0

    def handle_event(self, event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.OPTIONS)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.OPTIONS)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.OPTIONS[self.selected]
        return None

    def update(self):
        self._tick += 1

    def draw(self, surface):
        surface.fill(BG)
        self._draw_bg_pattern(surface)

        pulse = abs((self._tick % 120) - 60) / 60
        r = int(180 + 40 * pulse)
        title_col = (r, 0, int(180 + 40 * (1 - pulse)))
        draw_text(surface, t("menu_title"),    "title", title_col,
                  WIDTH // 2, HEIGHT // 2 - 130, "center")
        draw_text(surface, t("menu_subtitle"), "tiny",  COL_GRAY,
                  WIDTH // 2, HEIGHT // 2 - 88, "center")

        for i, key in enumerate(self.OPTIONS):
            y = HEIGHT // 2 - 30 + i * 52
            if i == self.selected:
                bar = pygame.Rect(WIDTH//2 - 120, y - 18, 240, 36)
                pygame.draw.rect(surface, (40, 0, 60), bar, border_radius=6)
                pygame.draw.rect(surface, COL_ACCENT, bar, 1, border_radius=6)
                col = COL_WHITE
            else:
                col = COL_GRAY
            draw_text(surface, t(key), "med", col, WIDTH // 2, y, "center")

    def _draw_bg_pattern(self, surface):
        offset = (self._tick // 2) % 40
        for i in range(-HEIGHT // 40, WIDTH // 40 + 2):
            x = i * 40 + offset
            col = (25, 15, 40)
            pygame.draw.line(surface, col, (x, 0), (x + HEIGHT, HEIGHT), 1)


class RecordsScreen:
    def __init__(self):
        self.records: list | None = None
        self.error: str | None = None

    def set_records(self, records: list):
        self.records = records

    def set_error(self, msg: str):
        self.error = msg
        self.records = []

    def handle_event(self, event) -> bool:
        """Retorna True si debe volver al menú."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN,
                              pygame.K_SPACE, pygame.K_BACKSPACE):
                return True
        return False

    def draw(self, surface):
        surface.fill(BG)
        draw_text(surface, t("records_title"), "big", COL_ACCENT,
                  WIDTH // 2, 40, "center")
        draw_glow_line(surface, 30, 65, WIDTH - 30, 65, PANEL_BORDER)

        if self.records is None:
            draw_text(surface, t("loading"), "med", COL_GRAY,
                      WIDTH // 2, HEIGHT // 2, "center")
        elif not self.records:
            msg = self.error or t("records_empty")
            draw_text(surface, msg, "small", COL_GRAY,
                      WIDTH // 2, HEIGHT // 2, "center")
        else:
            cols_x = [50, 100, 270, 360]
            headers = [t("records_rank"), t("records_name"),
                       t("records_score"), t("records_level")]
            for x, h in zip(cols_x, headers):
                draw_text(surface, h, "tiny", COL_ACCENT2, x, 90, "midleft")
            draw_glow_line(surface, 30, 105, WIDTH - 30, 105, PANEL_BORDER)

            for i, rec in enumerate(self.records):
                y = 120 + i * 30
                color = COL_GOLD if i == 0 else (COL_GRAY if i > 2 else COL_WHITE)
                medal = ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
                vals = [medal,
                        rec.get("name", "???")[:14],
                        f'{rec.get("score", 0):,}',
                        str(rec.get("level", "?"))]
                for x, v in zip(cols_x, vals):
                    draw_text(surface, v, "small", color, x, y, "midleft")

        draw_text(surface, t("records_back"), "tiny", COL_GRAY,
                  WIDTH // 2, HEIGHT - 24, "center")


FLAG_DATA = {
    "es": {
        "stripes": "horizontal",
        "bands": [
            ((198, 11,  30), 0.25),
            ((241, 191,  0), 0.50),
            ((198, 11,  30), 0.25),
        ]
    },
    "en": {
        "stripes": "uk",
        "bg":    (0,   36, 125),
        "cross": (207,  20,  43),
        "trim":  (255, 255, 255),
    },
    "de": {
        "stripes": "horizontal",
        "bands": [
            ((0,    0,   0), 0.333),
            ((221,   0,   0), 0.333),
            ((255, 206,   0), 0.334),
        ]
    },
    "fr": {
        "stripes": "vertical",
        "bands": [
            ((0,   35, 149), 0.333),
            ((255, 255, 255), 0.333),
            ((237,  41,  57), 0.334),
        ]
    },
    "ru": {
        "stripes": "horizontal",
        "bands": [
            ((255, 255, 255), 0.333),
            ((0,   57, 166), 0.333),
            ((213,  43,  30), 0.334),
        ]
    },
}

def draw_flag(surface, code: str, x: int, y: int, w: int = 36, h: int = 24):
    """Dibuja una bandera simplificada en (x, y) con tamaño w×h."""
    data = FLAG_DATA.get(code)
    if not data:
        return

    border = pygame.Rect(x - 1, y - 1, w + 2, h + 2)
    pygame.draw.rect(surface, (60, 50, 80), border, border_radius=3)

    clip = pygame.Rect(x, y, w, h)

    if data["stripes"] == "horizontal":
        oy = y
        for color, frac in data["bands"]:
            bh = max(1, int(h * frac))
            band = pygame.Rect(x, oy, w, bh)
            pygame.draw.rect(surface, color, band)
            oy += bh

    elif data["stripes"] == "vertical":
        ox = x
        for color, frac in data["bands"]:
            bw = max(1, int(w * frac))
            band = pygame.Rect(ox, y, bw, h)
            pygame.draw.rect(surface, color, band)
            ox += bw

    elif data["stripes"] == "uk":
        bg    = data["bg"]
        cross = data["cross"]
        trim  = data["trim"]
        pygame.draw.rect(surface, bg, clip)
        pygame.draw.rect(surface, trim, pygame.Rect(x, y + h//2 - 3, w, 6))
        pygame.draw.rect(surface, trim, pygame.Rect(x + w//2 - 3, y, 6, h))
        pygame.draw.rect(surface, cross, pygame.Rect(x, y + h//2 - 2, w, 4))
        pygame.draw.rect(surface, cross, pygame.Rect(x + w//2 - 2, y, 4, h))

    pygame.draw.rect(surface, (80, 70, 100), pygame.Rect(x, y, w, h), 1, border_radius=2)


class LangScreen:
    LANG_KEYS  = ["lang_es", "lang_en", "lang_de", "lang_fr", "lang_ru"]
    LANG_CODES = ["es",      "en",      "de",      "fr",      "ru"]
    LANG_NAMES = ["Español", "English", "Deutsch", "Français", "Русский"]

    FLAG_W, FLAG_H = 38, 25

    def __init__(self):
        self.selected = self.LANG_CODES.index(Lang.get()) \
                        if Lang.get() in self.LANG_CODES else 0

    def handle_event(self, event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.LANG_CODES)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.LANG_CODES)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.LANG_CODES[self.selected]
            elif event.key == pygame.K_ESCAPE:
                return "back"
        return None

    def draw(self, surface):
        surface.fill(BG)
        draw_text(surface, t("lang_title"), "big", COL_ACCENT,
                  WIDTH // 2, 50, "center")
        draw_glow_line(surface, 30, 80, WIDTH - 30, 80, PANEL_BORDER)

        row_h  = 54
        total  = len(self.LANG_CODES) * row_h
        start_y = HEIGHT // 2 - total // 2

        for i, (code, name) in enumerate(zip(self.LANG_CODES, self.LANG_NAMES)):
            cy = start_y + i * row_h
            active = (i == self.selected)

            if active:
                bar = pygame.Rect(WIDTH//2 - 155, cy - 20, 310, 40)
                pygame.draw.rect(surface, (40, 0, 60), bar, border_radius=6)
                pygame.draw.rect(surface, COL_ACCENT, bar, 1, border_radius=6)

            col = COL_WHITE if active else COL_GRAY

            text_surf = FONTS.get("med", FONTS.get("small")).render(name, True, col)
            total_w   = self.FLAG_W + 14 + text_surf.get_width()
            left_x    = WIDTH // 2 - total_w // 2

            flag_y = cy - self.FLAG_H // 2
            draw_flag(surface, code, left_x, flag_y, self.FLAG_W, self.FLAG_H)

            surface.blit(text_surf, (left_x + self.FLAG_W + 14,
                                     cy - text_surf.get_height() // 2))

        draw_text(surface, t("lang_back"), "tiny", COL_GRAY,
                  WIDTH // 2, HEIGHT - 24, "center")


def draw_pause_overlay(surface):
    draw_overlay(surface)
    draw_text(surface, t("paused"),      "big",   COL_ACCENT,
              COLS * CELL // 2, HEIGHT // 2 - 24, "center")
    draw_text(surface, t("paused_hint"), "small", COL_GRAY,
              COLS * CELL // 2, HEIGHT // 2 + 18, "center")


def draw_gameover_overlay(surface, score):
    draw_overlay(surface)
    draw_text(surface, t("game_over"), "big",   COL_ACCENT2,
              COLS * CELL // 2, HEIGHT // 2 - 50, "center")
    draw_text(surface, f"{t('score')}: {score}", "med", COL_WHITE,
              COLS * CELL // 2, HEIGHT // 2,      "center")


class NameEntry:
    MAX_LEN = 16

    def __init__(self):
        self.name = ""
        self.done = False
        self._tick = 0

    def handle_event(self, event) -> bool:
        """Retorna True cuando el jugador confirma el nombre."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and self.name.strip():
                self.done = True
                return True
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.unicode and len(self.name) < self.MAX_LEN:
                if event.unicode.isprintable():
                    self.name += event.unicode
        return False

    def draw(self, surface, score):
        draw_overlay(surface)
        self._tick += 1

        draw_text(surface, t("new_record"), "big", COL_GOLD,
                  COLS * CELL // 2, HEIGHT // 2 - 90, "center")
        draw_text(surface, f"{t('score')}: {score}", "small", COL_WHITE,
                  COLS * CELL // 2, HEIGHT // 2 - 52, "center")
        draw_text(surface, t("enter_name"), "small", COL_GRAY,
                  COLS * CELL // 2, HEIGHT // 2 - 10, "center")

        box = pygame.Rect(COLS * CELL // 2 - 130, HEIGHT // 2 + 12, 260, 38)
        pygame.draw.rect(surface, (30, 0, 45), box, border_radius=6)
        border_col = COL_ACCENT if (self._tick // 20) % 2 == 0 else PANEL_BORDER
        pygame.draw.rect(surface, border_col, box, 2, border_radius=6)

        cursor = "|" if (self._tick // 20) % 2 == 0 else ""
        draw_text(surface, self.name + cursor, "med", COL_WHITE,
                  COLS * CELL // 2, HEIGHT // 2 + 31, "center")

        draw_text(surface, t("name_hint"), "tiny", COL_GRAY,
                  COLS * CELL // 2, HEIGHT // 2 + 66, "center")


def draw_saving(surface, status: str):
    """status: 'saving' | 'saved' | 'no_internet'"""
    key_map = {
        "saving":      ("saving",      COL_GRAY),
        "saved":       ("saved",       COL_GREEN),
        "no_internet": ("no_internet", COL_ACCENT2),
    }
    key, color = key_map.get(status, ("saving", COL_GRAY))
    draw_overlay(surface)
    draw_text(surface, t(key), "med", color,
              COLS * CELL // 2, HEIGHT // 2, "center")


class LevelUpFlash:
    def __init__(self):
        self._frames = 0
        self._level  = 1

    def trigger(self, level: int):
        self._frames = 90
        self._level  = level

    def update(self):
        if self._frames > 0:
            self._frames -= 1

    def draw(self, surface):
        if self._frames <= 0:
            return
        ratio = self._frames / 90
        alpha = int(220 * ratio)
        ov = pygame.Surface((COLS * CELL, HEIGHT), pygame.SRCALPHA)
        ov.fill((120, 0, 180, int(60 * ratio)))
        surface.blit(ov, (0, 0))
        col = tuple(min(255, int(v * ratio)) for v in COL_ACCENT)
        draw_text(surface, t("level_up", self._level), "big", col,
                  COLS * CELL // 2, HEIGHT // 2, "center")

    @property
    def active(self):
        return self._frames > 0
    