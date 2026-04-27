"""색상 상수, 폰트 유틸, 타일 색상 매핑."""
import pygame
from pathlib import Path
from core.types import Element

# ── 기본 팔레트 ─────────────────────────────────────────────────
BG          = (15,  18,  28)
PANEL_DARK  = (22,  28,  42)
PANEL_MID   = (32,  42,  60)
BORDER      = (60,  80, 110)
DIVIDER     = (80, 100, 140)

WHITE  = (255, 255, 255)
GRAY   = (155, 155, 165)
DGRAY  = ( 80,  82,  92)
GREEN  = ( 75, 200,  90)
RED    = (220,  65,  65)
ORANGE = (230, 145,  45)
BLUE   = ( 75, 145, 230)
YELLOW = (230, 210,  55)
PURPLE = (160,  75, 220)
CYAN   = ( 80, 200, 215)

HP_BG  = ( 55,  18,  18)
HP_FG  = ( 75, 200,  75)
AR_BG  = ( 50,  44,  14)
AR_FG  = (200, 175,  45)

BTN_N  = ( 42,  56,  80)
BTN_H  = ( 62,  82, 118)
BTN_D  = ( 28,  36,  50)
BTN_B  = ( 85, 110, 155)

LOG_BG = ( 12,  16,  26)

# ── 타일 색상 (일반, 선택됨) ────────────────────────────────────
TILE_COLORS: dict[Element, tuple[tuple, tuple]] = {
    Element.NONE:   ((120, 122, 130), (160, 162, 170)),
    Element.NATURE: (( 45, 155,  65), ( 80, 200,  95)),
    Element.OCEAN:  (( 45, 105, 200), ( 75, 145, 230)),
    Element.FIRE:   ((200,  85,  35), (235, 120,  55)),
    Element.COLD:   (( 65, 175, 200), (100, 210, 225)),
    Element.EARTH:  ((140, 100,  40), (175, 135,  65)),
    Element.LIGHT:  ((200, 180,  50), (235, 215,  85)),
    Element.DARK:   ((110,  45, 165), (150,  75, 210)),
}

TILE_TEXT_COLOR: dict[Element, tuple] = {
    Element.NONE:   (220, 222, 228),
    Element.NATURE: (200, 240, 205),
    Element.OCEAN:  (200, 225, 255),
    Element.FIRE:   (255, 220, 200),
    Element.COLD:   (210, 245, 255),
    Element.EARTH:  (240, 220, 180),
    Element.LIGHT:  (255, 250, 200),
    Element.DARK:   (230, 200, 255),
}

ELEM_ICON: dict[Element, str] = {
    Element.NONE:   "무",
    Element.NATURE: "자",
    Element.OCEAN:  "해",
    Element.FIRE:   "화",
    Element.COLD:   "냉",
    Element.EARTH:  "대",
    Element.LIGHT:  "광",
    Element.DARK:   "칠",
}

# ── 폰트 ────────────────────────────────────────────────────────
_cache: dict[int, pygame.font.Font] = {}
_FONT = Path("C:/Windows/Fonts/malgun.ttf")


def get_font(size: int) -> pygame.font.Font:
    if size not in _cache:
        _cache[size] = (pygame.font.Font(str(_FONT), size)
                        if _FONT.exists()
                        else pygame.font.SysFont("malgungothic", size))
    return _cache[size]


def render(text: str, size: int, color=WHITE) -> pygame.Surface:
    return get_font(size).render(text, True, color)


def draw_bar(surf: pygame.Surface, rect: pygame.Rect,
             cur: int | float, max_: int | float,
             fg: tuple, bg: tuple, radius: int = 3):
    pygame.draw.rect(surf, bg, rect, border_radius=radius)
    if max_ > 0:
        w = int(rect.width * min(cur, max_) / max_)
        pygame.draw.rect(surf, fg, pygame.Rect(rect.x, rect.y, w, rect.height),
                         border_radius=radius)
    pygame.draw.rect(surf, BORDER, rect, 1, border_radius=radius)
