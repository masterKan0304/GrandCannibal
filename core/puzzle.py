"""퍼즐 보드 — 6×5 타일 그리드, 드래그 연결, 낙하 애니메이션."""
from __future__ import annotations
import random
from dataclasses import dataclass, field
from typing import Optional
from core.types import Element


@dataclass
class Tile:
    element: Element
    selected: bool = False
    fall_y: float = 0.0    # 목표 위치 대비 위쪽 픽셀 오프셋 (0 = 안착)

    def update_fall(self, speed: float = 14.0):
        if self.fall_y > 0:
            self.fall_y = max(0.0, self.fall_y - speed)


class PuzzleBoard:
    ROWS = 5
    COLS = 6
    _VISUAL_STRIDE = 90    # 낙하 거리 계산용 (픽셀)

    def __init__(self, tile_pool: list[Element]):
        self.tile_pool = tile_pool
        self.grid: list[list[Optional[Tile]]] = [
            [None] * self.COLS for _ in range(self.ROWS)
        ]
        self.drag_chain: list[tuple[int, int]] = []
        self.drag_element: Optional[Element] = None
        self.dragging: bool = False
        self._fill_initial()

    # ── 초기화 ────────────────────────────────────────────────

    def _rand_tile(self, fall_y: float = 0.0) -> Tile:
        return Tile(element=random.choice(self.tile_pool), fall_y=fall_y)

    def _fill_initial(self):
        for r in range(self.ROWS):
            for c in range(self.COLS):
                self.grid[r][c] = Tile(element=random.choice(self.tile_pool))

    # ── 매 프레임 업데이트 ────────────────────────────────────

    def update(self):
        for row in self.grid:
            for t in row:
                if t:
                    t.update_fall()

    def is_settling(self) -> bool:
        return any(t.fall_y > 0 for row in self.grid for t in row if t)

    # ── 드래그 입력 ───────────────────────────────────────────

    def on_mouse_down(self, row: int, col: int) -> bool:
        tile = self.grid[row][col]
        if tile is None:
            return False
        self.drag_chain = [(row, col)]
        self.drag_element = tile.element
        self.dragging = True
        tile.selected = True
        return True

    def on_mouse_move(self, row: int, col: int):
        if not self.dragging:
            return

        if (row, col) in self.drag_chain:
            # 되돌아가기: 이후 타일 선택 해제
            idx = self.drag_chain.index((row, col))
            for r, c in self.drag_chain[idx + 1:]:
                t = self.grid[r][c]
                if t:
                    t.selected = False
            self.drag_chain = self.drag_chain[:idx + 1]
            return

        last_r, last_c = self.drag_chain[-1]
        if abs(row - last_r) + abs(col - last_c) != 1:
            return  # 4방향 인접 아님

        tile = self.grid[row][col]
        if tile and tile.element == self.drag_element:
            self.drag_chain.append((row, col))
            tile.selected = True

    def on_mouse_up(self) -> Optional[tuple[Element, int]]:
        """드래그 종료. (속성, 개수) 반환. 없으면 None."""
        if not self.dragging:
            return None

        element = self.drag_element
        count = len(self.drag_chain)

        for r, c in self.drag_chain:
            self.grid[r][c] = None

        self.drag_chain = []
        self.drag_element = None
        self.dragging = False

        self._apply_gravity()
        return (element, count) if count > 0 else None

    def cancel_drag(self):
        for r, c in self.drag_chain:
            t = self.grid[r][c]
            if t:
                t.selected = False
        self.drag_chain = []
        self.drag_element = None
        self.dragging = False

    # ── 중력 & 리필 ───────────────────────────────────────────

    def _apply_gravity(self):
        S = self._VISUAL_STRIDE
        for c in range(self.COLS):
            # 아래에서 위 순서로 존재하는 타일 수집
            existing = [
                self.grid[r][c]
                for r in range(self.ROWS - 1, -1, -1)
                if self.grid[r][c] is not None
            ]
            gap_count = self.ROWS - len(existing)

            # 기존 타일 아래부터 재배치
            for i, tile in enumerate(existing):
                self.grid[self.ROWS - 1 - i][c] = tile
                tile.selected = False

            # 빈 자리에 새 타일 (위에서 낙하)
            for i in range(gap_count):
                target_row = gap_count - 1 - i
                fall_dist = float((i + 1) * S)
                self.grid[target_row][c] = self._rand_tile(fall_y=fall_dist)
