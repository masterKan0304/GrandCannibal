"""전투 화면 — 포켓몬식 대면 / 로그 박스가 전투↔퍼즐 경계 역할."""
from __future__ import annotations
from pathlib import Path
import pygame
from core.battle import Battle, Phase, Result
from core.cannibal import Cannibal
from core.puzzle import PuzzleBoard
from core.types import Element
from ui.colors import (
    BG, BORDER, DIVIDER,
    WHITE, GRAY, DGRAY, GREEN, RED, ORANGE, BLUE, YELLOW,
    BTN_N, BTN_H, BTN_B,
    HP_BG, HP_FG, AR_BG, AR_FG,
    TILE_COLORS, TILE_TEXT_COLOR, ELEM_ICON,
    render, get_font,
)

SW, SH = 720, 1280

# ── 레이아웃 상수 ─────────────────────────────────────────────
SPLIT      = 640          # 전투 배경 / 퍼즐 배경 경계

# 로그 박스 (경계 역할 — 전투 하단에 붙어서 퍼즐 위를 덮음)
LOG_Y      = 548
LOG_H      = 105
LOG_BOTTOM = LOG_Y + LOG_H   # 653

# 퍼즐 보드
TILE_SZ = 85
GAP     = 5
STRIDE  = TILE_SZ + GAP
BOARD_W = 6 * TILE_SZ + 5 * GAP   # 535
BOARD_H = 5 * TILE_SZ + 4 * GAP   # 445
BOARD_X = (SW - BOARD_W) // 2     # 92
BOARD_Y = LOG_BOTTOM + 48          # 701

# 스프라이트 중심점
ENEMY_CX, ENEMY_CY  = 510, 148
ENEMY_SZ             = (222, 222)
PLAYER_CX, PLAYER_CY = 158, 465
PLAYER_SZ             = (215, 215)
GROUND_Y             = LOG_Y - 10  # 바닥선

# ── 속성 액센트 색 ────────────────────────────────────────────
ELEM_ACC = {
    Element.NONE:   (130, 135, 148),
    Element.NATURE: ( 72, 200,  88),
    Element.OCEAN:  ( 68, 148, 228),
    Element.FIRE:   (228,  92,  38),
    Element.COLD:   ( 88, 210, 228),
    Element.EARTH:  (165, 118,  48),
    Element.LIGHT:  (228, 208,  60),
    Element.DARK:   (155,  68, 215),
}

# ── 스프라이트 로더 (절대경로) ────────────────────────────────
_sprite_cache: dict[str, pygame.Surface | None] = {}
_ROOT = Path(__file__).parent.parent / "Sprites" / "Cannibal"
_NAME_MAP = {"엘란": "Elran", "엘란②": "Elran"}


def _load_sprite(entity, view: str,
                 size: tuple[int, int]) -> pygame.Surface | None:
    raw  = getattr(entity, "sprite_name", None) or entity.name
    eng  = _NAME_MAP.get(raw, raw)
    key  = f"{eng}_{view}_{size[0]}x{size[1]}"
    if key in _sprite_cache:
        return _sprite_cache[key]
    candidates = [
        _ROOT / f"{eng}_{view}.png",
        _ROOT / eng / f"{eng}_{view}.png",
    ]
    surf = None
    for p in candidates:
        if p.exists():
            try:
                img  = pygame.image.load(str(p)).convert_alpha()
                surf = pygame.transform.smoothscale(img, size)
                break
            except Exception:
                pass
    _sprite_cache[key] = surf
    return surf


# ── UI 헬퍼 ──────────────────────────────────────────────────

def _panel(s: pygame.Surface, rect: pygame.Rect, bg: tuple,
           radius: int = 14,
           border: tuple | None = None, bw: int = 2):
    pygame.draw.rect(s, bg, rect, border_radius=radius)
    if border:
        pygame.draw.rect(s, border, rect, bw, border_radius=radius)


def _bar(s: pygame.Surface, rect: pygame.Rect,
         cur: int | float, max_: int | float, fg: tuple, bg: tuple):
    r = rect.height // 2
    pygame.draw.rect(s, bg, rect, border_radius=r)
    if max_ > 0 and cur > 0:
        w = max(r * 2, int(rect.width * min(cur, max_) / max_))
        pygame.draw.rect(s, fg,
                         pygame.Rect(rect.x, rect.y, w, rect.height),
                         border_radius=r)
        # 하이라이트
        hi = tuple(min(255, c + 55) for c in fg)
        h  = rect.height // 3
        hr = pygame.Rect(rect.x + 4, rect.y + 2, w - 8, h)
        if hr.width > 0:
            pygame.draw.rect(s, hi, hr, border_radius=h // 2)
    pygame.draw.rect(s, (0, 0, 0), rect, 1, border_radius=r)


def _shadow(s: pygame.Surface, cx: int, cy: int, rx: int = 72, ry: int = 18):
    pygame.draw.ellipse(s, (10, 12, 22),
                        pygame.Rect(cx - rx, cy - ry, rx * 2, ry * 2))


def _sprite(s: pygame.Surface, entity, view: str,
            size: tuple, cx: int, cy: int):
    surf = _load_sprite(entity, view, size)
    if surf:
        s.blit(surf, surf.get_rect(center=(cx, cy)))
    else:
        # 폴백: 속성색 원
        acc = ELEM_ACC.get(entity.element, GRAY)
        r   = min(size) // 2
        pygame.draw.circle(s, acc, (cx, cy), r)
        pygame.draw.circle(s, WHITE, (cx, cy), r, 2)
        lbl = render(entity.name[:3], 22, WHITE)
        s.blit(lbl, lbl.get_rect(center=(cx, cy)))


# ── 스테이터스 패널 ───────────────────────────────────────────

def _enemy_panel(s: pygame.Surface, monster, battle, rect: pygame.Rect):
    acc = ELEM_ACC.get(monster.element, GRAY)
    _panel(s, rect, (24, 28, 48), radius=16, border=acc, bw=2)
    px, py = rect.x + 12, rect.y + 10

    # 이름
    s.blit(render(monster.name, 21, WHITE), (px, py))
    # 속성 뱃지
    bg_r = pygame.Rect(rect.right - 66, py + 3, 52, 19)
    pygame.draw.rect(s, acc, bg_r, border_radius=10)
    bl = render(monster.element.value, 13, WHITE)
    s.blit(bl, bl.get_rect(center=bg_r.center))
    py += 28

    # HP 바
    s.blit(render("HP", 13, GRAY), (px, py + 2))
    _bar(s, pygame.Rect(px + 26, py, rect.width - 48, 15),
         monster.current_hp, monster.max_hp, HP_FG, HP_BG)
    py += 20
    s.blit(render(f"{monster.current_hp} / {monster.max_hp}", 12, GRAY), (px, py))
    py += 17

    # 갑각 바
    if monster.max_armor > 0:
        lbl_txt = monster.armor_type.value
        s.blit(render(lbl_txt, 13, YELLOW), (px, py + 1))
        lw = get_font(13).size(lbl_txt)[0] + 6
        _bar(s, pygame.Rect(px + lw, py, rect.width - lw - 22, 12),
             monster.current_armor, monster.max_armor, AR_FG, AR_BG)
        py += 17
        s.blit(render(f"{monster.current_armor} / {monster.max_armor}", 12, GRAY), (px, py))
        py += 14

    py += 6
    # 도트 카운터
    cnt      = battle.turns_left
    nxt      = battle.next_enemy_action
    dot_col  = RED if cnt == 1 else ORANGE if cnt == 2 else acc
    max_t    = monster.turn_interval
    dot_r    = 6
    for i in range(max_t):
        dc  = dot_col if i < cnt else (45, 50, 72)
        dcx = px + i * 17 + dot_r
        pygame.draw.circle(s, dc, (dcx, py + dot_r), dot_r)
        pygame.draw.circle(s, (0, 0, 0), (dcx, py + dot_r), dot_r, 1)
    nxt_name = "방어" if nxt.is_defend else nxt.name
    s.blit(render(f"→ {nxt_name}", 13, dot_col),
           (px + max_t * 17 + 6, py + 1))


def _player_panel(s: pygame.Surface, cannibal: Cannibal, rect: pygame.Rect):
    acc = ELEM_ACC.get(cannibal.element, GRAY)
    _panel(s, rect, (18, 42, 28), radius=16, border=acc, bw=2)
    px, py = rect.x + 12, rect.y + 10

    # 이름 + 속성
    s.blit(render(cannibal.name, 21, WHITE), (px, py))
    bg_r = pygame.Rect(rect.right - 66, py + 3, 52, 19)
    pygame.draw.rect(s, acc, bg_r, border_radius=10)
    bl = render(cannibal.element.value, 13, WHITE)
    s.blit(bl, bl.get_rect(center=bg_r.center))
    py += 28

    # HP 바
    s.blit(render("HP", 13, GRAY), (px, py + 2))
    _bar(s, pygame.Rect(px + 26, py, rect.width - 48, 15),
         cannibal.current_hp, cannibal.max_hp, HP_FG, HP_BG)
    py += 20
    s.blit(render(f"{cannibal.current_hp} / {cannibal.max_hp}", 12, GRAY), (px, py))
    py += 17

    # 상태이상
    for eff in cannibal.status_effects:
        ea = ELEM_ACC.get(eff.element, GREEN)
        er = pygame.Rect(px, py, rect.width - 24, 22)
        _panel(s, er, (15, 38, 22), radius=11, border=ea, bw=1)
        s.blit(render(f"◎ {eff.name}  {eff.duration}턴", 13, GREEN), (px + 6, py + 3))
        py += 26


# ── 그리드 좌표 변환 ──────────────────────────────────────────

def _grid_pos(sx: int, sy: int):
    col = (sx - BOARD_X) // STRIDE
    row = (sy - BOARD_Y) // STRIDE
    if not (0 <= col < 6 and 0 <= row < 5):
        return None, None
    if (sx - BOARD_X) % STRIDE >= TILE_SZ:
        return None, None
    if (sy - BOARD_Y) % STRIDE >= TILE_SZ:
        return None, None
    return row, col


# ── 메인 화면 클래스 ─────────────────────────────────────────

class BattleScreen:
    def __init__(self, screen: pygame.Surface,
                 party: list[Cannibal], stage: int):
        self.screen = screen
        self.party  = party
        self.stage  = stage

        from data.monsters import make_scarecrow
        monster = make_scarecrow(stage)
        self.battle = Battle(party, monster)
        self.board  = PuzzleBoard(self.battle.tile_pool)

        self._switching   = False
        self._end_btn     = pygame.Rect(SW // 2 - 130, SH // 2 + 60, 260, 56)
        self._end_btn_hov = False

        self._party_rects: list[pygame.Rect] = []
        self._build_party_rects()

        # 배경 Surface (한 번만 렌더링)
        self._battle_bg = self._make_battle_bg()
        self._puzzle_bg = self._make_puzzle_bg()

    # ── 배경 생성 ─────────────────────────────────────────────

    def _make_battle_bg(self) -> pygame.Surface:
        surf = pygame.Surface((SW, SPLIT))
        # 하늘 그라디언트
        sky_t, sky_b = (34, 38, 65), (20, 24, 46)
        for y in range(GROUND_Y):
            t = y / max(1, GROUND_Y)
            c = tuple(int(sky_t[i] + (sky_b[i] - sky_t[i]) * t) for i in range(3))
            pygame.draw.line(surf, c, (0, y), (SW, y))
        # 바닥 그라디언트
        gnd_t, gnd_b = (26, 30, 50), (16, 20, 40)
        for y in range(GROUND_Y, SPLIT):
            t = (y - GROUND_Y) / max(1, SPLIT - GROUND_Y)
            c = tuple(int(gnd_t[i] + (gnd_b[i] - gnd_t[i]) * t) for i in range(3))
            pygame.draw.line(surf, c, (0, y), (SW, y))
        # 스트라이프 텍스처
        st = pygame.Surface((SW, 1), pygame.SRCALPHA)
        st.fill((255, 255, 255, 9))
        for y in range(0, SPLIT, 18):
            surf.blit(st, (0, y))
        # 바닥 구분선
        pygame.draw.line(surf, (48, 54, 85), (0, GROUND_Y), (SW, GROUND_Y), 1)
        return surf

    def _make_puzzle_bg(self) -> pygame.Surface:
        surf = pygame.Surface((SW, SH - SPLIT))
        for y in range(SH - SPLIT):
            t = y / max(1, SH - SPLIT)
            top, bot = (14, 18, 32), (10, 13, 26)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            pygame.draw.line(surf, c, (0, y), (SW, y))
        return surf

    def _build_party_rects(self):
        self._party_rects.clear()
        y0 = BOARD_Y + BOARD_H + 14
        for i in range(len(self.party)):
            self._party_rects.append(pygame.Rect(10 + i * 220, y0, 210, 74))

    # ── 이벤트 ────────────────────────────────────────────────

    def handle(self, events):
        for e in events:
            r = self._handle_event(e)
            if r is not None:
                return r
        return None

    def _handle_event(self, e: pygame.event.Event):
        b = self.battle

        if b.phase == Phase.BATTLE_END:
            if e.type == pygame.MOUSEMOTION:
                self._end_btn_hov = self._end_btn.collidepoint(e.pos)
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self._end_btn.collidepoint(e.pos):
                    return self._on_end()
            return None

        if self._switching:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self._switching = False
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i, rect in enumerate(self._party_rects):
                    if rect.collidepoint(e.pos):
                        if i != b.active_idx and self.party[i].is_alive:
                            b.player_switch(i)
                            self._switching = False
                        return None
            return None

        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            r, c = _grid_pos(e.pos[0], e.pos[1])
            if r is not None:
                self.board.on_mouse_down(r, c)
            else:
                for i, rect in enumerate(self._party_rects):
                    if rect.collidepoint(e.pos):
                        if i != b.active_idx and self.party[i].is_alive:
                            self._switching = True
                        return None

        elif e.type == pygame.MOUSEMOTION:
            if self.board.dragging:
                r, c = _grid_pos(e.pos[0], e.pos[1])
                if r is not None:
                    self.board.on_mouse_move(r, c)

        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            result = self.board.on_mouse_up()
            if result:
                elem, count = result
                b.process_drag(elem, count)

        elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            if self.board.dragging:
                self.board.cancel_drag()

        return None

    def _on_end(self):
        if self.battle.result == Result.PLAYER_WIN:
            return BattleScreen(self.screen, self.party, self.stage + 1)
        from ui.main_menu import MainMenuScreen
        return MainMenuScreen(self.screen)

    # ── 전체 그리기 ───────────────────────────────────────────

    def draw(self):
        s = self.screen
        self.board.update()

        # 1. 배경 두 영역
        s.blit(self._battle_bg, (0, 0))
        s.blit(self._puzzle_bg, (0, SPLIT))

        # 2. 전투 내용
        self._draw_combat(s)

        # 3. 경계 로그 박스 (전투 위에 그려서 경계선 역할)
        self._draw_log_separator(s)

        # 4. 퍼즐 내용
        self._draw_puzzle(s)

        # 5. 종료 오버레이
        if self.battle.phase == Phase.BATTLE_END:
            self._draw_end_overlay(s)

    # ── 전투 영역 ─────────────────────────────────────────────

    def _draw_combat(self, s: pygame.Surface):
        m  = self.battle.monster
        ac = self.battle.active

        # 그림자
        _shadow(s, ENEMY_CX,  GROUND_Y - 5,  rx=88,  ry=20)
        _shadow(s, PLAYER_CX, GROUND_Y + 60, rx=90,  ry=22)

        # 스프라이트
        _sprite(s, m,  "Front", ENEMY_SZ,  ENEMY_CX,  ENEMY_CY)
        _sprite(s, ac, "Back",  PLAYER_SZ, PLAYER_CX, PLAYER_CY)

        # 적 스테이터스 패널 (좌측 상단)
        ep_h = 172 if m.max_armor > 0 else 148
        _enemy_panel(s, m, self.battle, pygame.Rect(8, 8, 304, ep_h))

        # Stage 뱃지 (우상단)
        stg_r = pygame.Rect(SW - 90, 8, 80, 26)
        _panel(s, stg_r, (32, 38, 62), radius=13, border=DIVIDER, bw=1)
        sl = render(f"Stage {self.stage}", 13, GRAY)
        s.blit(sl, sl.get_rect(center=stg_r.center))

        # 플레이어 스테이터스 패널 (우측 — 스프라이트 옆)
        eff_h = len(ac.status_effects) * 26
        pp_h  = 98 + eff_h
        pp    = pygame.Rect(PLAYER_CX + PLAYER_SZ[0] // 2 + 8,
                            PLAYER_CY - pp_h // 2,
                            SW - (PLAYER_CX + PLAYER_SZ[0] // 2 + 16),
                            pp_h)
        # 패널이 LOG_Y를 넘지 않도록 클램프
        if pp.bottom > LOG_Y - 4:
            pp.bottom = LOG_Y - 4
        _player_panel(s, ac, pp)

        # 교체 힌트
        hint_col = YELLOW if self._switching else DGRAY
        hint     = "교체할 카드 선택…" if self._switching else "카드 클릭 → 교체"
        s.blit(render(hint, 12, hint_col), (pp.x + 10, pp.bottom + 4))

    # ── 경계 로그 박스 ────────────────────────────────────────

    def _draw_log_separator(self, s: pygame.Surface):
        """전투↔퍼즐 경계 역할 겸 전투 로그."""
        LOG_BG_COL  = (8, 10, 20)
        LOG_TOP_COL = (72, 100, 160)   # 상단 테두리 강조색
        LOG_BOT_COL = (40,  55,  90)   # 하단 테두리

        rect = pygame.Rect(0, LOG_Y, SW, LOG_H)

        # 배경
        pygame.draw.rect(s, LOG_BG_COL, rect)

        # 상단 강조선 (전투 구역 끝 표시)
        pygame.draw.line(s, LOG_TOP_COL, (0, LOG_Y),     (SW, LOG_Y),     3)
        # 하단 강조선 (퍼즐 구역 시작 표시)
        pygame.draw.line(s, LOG_BOT_COL, (0, LOG_BOTTOM), (SW, LOG_BOTTOM), 2)

        # "전투 로그" 레이블
        lbl = render("전투 로그", 13, (80, 105, 155))
        s.blit(lbl, (12, LOG_Y + 5))

        # 구분선 (레이블 아래)
        pygame.draw.line(s, (30, 38, 65),
                         (12, LOG_Y + 22), (SW - 12, LOG_Y + 22), 1)

        # 로그 메시지
        lines = self.battle.log
        lsz, lh = 14, 19
        avail   = LOG_H - 28
        max_l   = avail // lh
        for i, msg in enumerate(lines[-max_l:]):
            col = WHITE if i == max_l - 1 else GRAY
            s.blit(render(msg, lsz, col), (12, LOG_Y + 26 + i * lh))

    # ── 퍼즐 영역 ─────────────────────────────────────────────

    def _draw_puzzle(self, s: pygame.Surface):
        # 정보바
        info_y = LOG_BOTTOM + 10
        cnt    = self.battle.turns_left
        c_col  = RED if cnt == 1 else ORANGE if cnt == 2 else WHITE
        s.blit(render(f"적 행동까지  {cnt}턴", 16, c_col), (BOARD_X, info_y))

        if self.board.dragging and self.board.drag_element:
            elem = self.board.drag_element
            n    = len(self.board.drag_chain)
            dl   = render(f"{elem.value} ×{n}", 16, YELLOW)
            s.blit(dl, (BOARD_X + BOARD_W - dl.get_width(), info_y))

        if self._switching:
            sw = render("교체할 카드 클릭  (ESC: 취소)", 14, YELLOW)
            s.blit(sw, sw.get_rect(centerx=SW // 2, y=info_y + 20))

        self._draw_board(s)
        self._draw_party_cards(s)
        self._draw_action_ref(s)

    def _draw_board(self, s: pygame.Surface):
        for r in range(self.board.ROWS):
            for c in range(self.board.COLS):
                tile = self.board.grid[r][c]
                if tile is None:
                    continue
                tx = BOARD_X + c * STRIDE
                ty = BOARD_Y + r * STRIDE - int(tile.fall_y)
                self._draw_tile(s, tile, tx, ty, (r, c) in self.board.drag_chain)

    def _draw_tile(self, s: pygame.Surface, tile, tx: int, ty: int, in_chain: bool):
        base_c, sel_c = TILE_COLORS.get(tile.element, ((85, 90, 108), (115, 120, 138)))
        col  = sel_c if (tile.selected or in_chain) else base_c
        rect = pygame.Rect(tx, ty, TILE_SZ, TILE_SZ)

        pygame.draw.rect(s, col, rect, border_radius=14)

        # 상단 하이라이트
        hi_c = tuple(min(255, c + 48) for c in col)
        hi_r = pygame.Rect(tx + 5, ty + 5, TILE_SZ - 10, TILE_SZ // 3)
        pygame.draw.rect(s, hi_c, hi_r, border_radius=9)

        # 하단 그림자
        sh_c = tuple(max(0, c - 32) for c in col)
        sh_r = pygame.Rect(tx + 5, ty + TILE_SZ * 2 // 3,
                           TILE_SZ - 10, TILE_SZ // 4)
        pygame.draw.rect(s, sh_c, sh_r, border_radius=6)

        bw = 2 if (tile.selected or in_chain) else 1
        bc = WHITE if (tile.selected or in_chain) else (0, 0, 0)
        pygame.draw.rect(s, bc, rect, bw, border_radius=14)

        icon  = ELEM_ICON.get(tile.element, "?")
        txt_c = TILE_TEXT_COLOR.get(tile.element, WHITE)
        ico_s = render(icon, 30, txt_c)
        s.blit(ico_s, ico_s.get_rect(center=rect.center))

    def _draw_party_cards(self, s: pygame.Surface):
        for i, rect in enumerate(self._party_rects):
            c         = self.party[i]
            is_active = (i == self.battle.active_idx)
            selectable = self._switching and i != self.battle.active_idx and c.is_alive

            if not c.is_alive:
                bg, bdr = (12, 14, 24), DGRAY
            elif is_active:
                bg, bdr = (18, 48, 28), GREEN
            elif selectable:
                bg, bdr = (20, 32, 58), BLUE
            else:
                bg, bdr = (22, 26, 44), BORDER

            _panel(s, rect, bg, radius=12, border=bdr, bw=2)

            nc = WHITE if c.is_alive else DGRAY
            s.blit(render(c.name, 16, nc), (rect.x + 10, rect.y + 7))
            if is_active:
                s.blit(render("▶ 전투 중", 12, GREEN), (rect.x + 10, rect.y + 26))

            hp_r = pygame.Rect(rect.x + 10, rect.y + 44, rect.width - 20, 11)
            _bar(s, hp_r, c.current_hp, c.max_hp, HP_FG, HP_BG)
            s.blit(render(f"{c.current_hp}/{c.max_hp}", 11, GRAY),
                   (rect.x + 10, rect.y + 58))

    def _draw_action_ref(self, s: pygame.Surface):
        rx = BOARD_X + BOARD_W + 8
        if rx + 104 > SW:
            return
        ry = BOARD_Y
        s.blit(render("행동", 13, DGRAY), (rx, ry - 18))
        for a in self.battle.active.actions:
            bc, _ = TILE_COLORS.get(a.element, ((70, 75, 95), (100, 105, 125)))
            bg    = tuple(max(0, c - 28) for c in bc)
            ar    = pygame.Rect(rx, ry, SW - rx - 6, 38)
            _panel(s, ar, bg, radius=10, border=bc, bw=1)
            s.blit(render(a.name, 12, WHITE), (rx + 5, ry + 4))
            s.blit(render(f"{a.element.value}×{a.cost}", 11, GRAY), (rx + 5, ry + 20))
            ry += 44
            if ry + 44 > SH - 8:
                break

    # ── 종료 오버레이 ─────────────────────────────────────────

    def _draw_end_overlay(self, s: pygame.Surface):
        ov = pygame.Surface((SW, SH), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 170))
        s.blit(ov, (0, 0))

        win   = self.battle.result == Result.PLAYER_WIN
        title = render("승리!" if win else "패배...", 68, GREEN if win else RED)
        s.blit(title, title.get_rect(centerx=SW // 2, centery=SH // 2 - 70))

        bc = BTN_H if self._end_btn_hov else BTN_N
        _panel(s, self._end_btn, bc, radius=14, border=BTN_B, bw=2)
        lbl = render("다음 전투" if win else "메인 메뉴로", 24, WHITE)
        s.blit(lbl, lbl.get_rect(center=self._end_btn.center))
