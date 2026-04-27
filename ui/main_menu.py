"""메인 메뉴 — 9:16 해상도 (720×1280)."""
from __future__ import annotations
import pygame
from ui.colors import BG, BORDER, DIVIDER, WHITE, GREEN, GRAY, DGRAY
from ui.colors import BTN_N, BTN_H, BTN_B, render, get_font


class _Btn:
    def __init__(self, rect: pygame.Rect, text: str, sz: int = 24):
        self.rect = rect
        self.text = text
        self.sz   = sz
        self._hov = False

    def handle(self, e: pygame.event.Event) -> bool:
        if e.type == pygame.MOUSEMOTION:
            self._hov = self.rect.collidepoint(e.pos)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            return self.rect.collidepoint(e.pos)
        return False

    def draw(self, s: pygame.Surface):
        pygame.draw.rect(s, BTN_H if self._hov else BTN_N, self.rect, border_radius=8)
        pygame.draw.rect(s, BTN_B, self.rect, 2, border_radius=8)
        lbl = render(self.text, self.sz)
        s.blit(lbl, lbl.get_rect(center=self.rect.center))


class MainMenuScreen:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        W, H = screen.get_size()
        cx = W // 2
        self._btn_start = _Btn(pygame.Rect(cx - 130, H // 2 + 20,  260, 58), "게임 시작", 26)
        self._btn_quit  = _Btn(pygame.Rect(cx - 130, H // 2 + 96,  260, 58), "종료",     26)

    def handle(self, events):
        for e in events:
            if self._btn_start.handle(e):
                return self._go_battle()
            if self._btn_quit.handle(e):
                import sys; pygame.quit(); sys.exit()
        return None

    def _go_battle(self):
        from ui.battle_screen import BattleScreen
        from data.cannibals import make_elan
        party = [make_elan(1), make_elan(2)]
        return BattleScreen(self.screen, party, stage=1)

    def draw(self):
        s = self.screen
        W, H = s.get_size()
        s.fill(BG)

        title = render("그랜드 캐니벌", 52, GREEN)
        s.blit(title, title.get_rect(centerx=W // 2, y=H // 3 - 40))
        sub = render("GRAND CANNIBAL", 20, DGRAY)
        s.blit(sub, sub.get_rect(centerx=W // 2, y=H // 3 + 26))
        pygame.draw.line(s, DIVIDER,
                         (W // 2 - 180, H // 3 + 60),
                         (W // 2 + 180, H // 3 + 60), 1)

        self._btn_start.draw(s)
        self._btn_quit.draw(s)

        ver = render("Prototype v0.2", 15, DGRAY)
        s.blit(ver, (16, H - 28))
