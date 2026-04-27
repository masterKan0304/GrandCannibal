"""전투 엔진 — 퍼즐 타일 기반 행동 시스템."""
from __future__ import annotations
import math
from enum import Enum, auto
from typing import Optional

from core.cannibal import Cannibal
from core.monster import Monster, Pattern
from core.action import Action
from core.types import ArmorType, DamageType, Element, get_type_mult


class Phase(Enum):
    PUZZLE      = auto()   # 플레이어가 타일 드래그
    SWITCHING   = auto()   # 교체 대상 선택 중
    BATTLE_END  = auto()


class Result(Enum):
    ONGOING     = auto()
    PLAYER_WIN  = auto()
    PLAYER_LOSE = auto()


# ── 피해 계산 ──────────────────────────────────────────────────

def _phys(atk: int, power: int, defense: int) -> int:
    return max(1, math.floor(atk * power / 100 * 100 / (100 + defense)))


def _spc(spc: int, power: int, resistance: int) -> int:
    return max(1, math.floor(spc * power / 100 * 100 / (100 + resistance)))


def resolve_damage(
    atk_stat: int, spc_stat: int,
    skill_elem: Element, damage_type: DamageType, power: int,
    defender,
) -> tuple[int, int, float]:
    """Returns (hp_dmg, armor_dmg, type_mult)."""
    type_mult = get_type_mult(skill_elem, defender.element)

    if damage_type == DamageType.SPECIAL:
        raw = _spc(spc_stat, power, defender.resistance)
        return math.floor(raw * type_mult), 0, type_mult

    raw = _phys(atk_stat, power, defender.defense)

    armor_mult = 1.0
    if defender.armor_type == ArmorType.SKIN:
        armor_mult = 1.5 if damage_type == DamageType.SLASH else 0.5
    elif defender.armor_type == ArmorType.CARAPACE:
        armor_mult = 1.5 if damage_type == DamageType.STRIKE else 0.5

    if defender.current_armor > 0:
        armor_dmg = math.floor(raw * type_mult * armor_mult)
        overflow  = max(0, armor_dmg - defender.current_armor)
        armor_dmg = min(armor_dmg, defender.current_armor)
        return overflow, armor_dmg, type_mult
    else:
        return math.floor(raw * type_mult), 0, type_mult


# ── 전투 클래스 ────────────────────────────────────────────────

class Battle:
    def __init__(self, party: list[Cannibal], monster: Monster):
        self.party   = party
        self.active_idx = 0
        self.monster = monster
        self.phase   = Phase.PUZZLE
        self.result  = Result.ONGOING
        self.log: list[str] = []

        self._turns_left: int = monster.turn_interval

        # 파티 전체 타일 풀 계산
        pool_set: set[Element] = set()
        for c in self.party:
            pool_set.update(c.tile_elements)
        self.tile_pool: list[Element] = list(pool_set)

        self.log.append("전투 시작!")

    # ── 공개 속성 ──────────────────────────────────────────────

    @property
    def active(self) -> Cannibal:
        return self.party[self.active_idx]

    @property
    def turns_left(self) -> int:
        return self._turns_left

    @property
    def next_enemy_action(self) -> Pattern:
        return self.monster.peek_next_pattern()

    def alive_party_indices(self) -> list[int]:
        return [i for i, c in enumerate(self.party) if c.is_alive]

    # ── 플레이어 행동 ─────────────────────────────────────────

    def process_drag(self, element: Element, count: int):
        """타일 드래그 완료 처리. 1턴 소모."""
        if self.phase != Phase.PUZZLE:
            return

        action_queue = self.active.resolve_tiles(element, count)
        if not action_queue:
            self.log.append(f"{element.value} 타일 {count}개 — 대응 행동 없음.")
        else:
            self.log.append(f"▶ {element.value} 타일 {count}개 사용")
            for action, times in action_queue:
                for _ in range(times):
                    self._execute_action(action)
                    if self.phase == Phase.BATTLE_END:
                        return

        self._spend_turn()

    def player_switch(self, target_idx: int) -> bool:
        """교체 — 1턴 소모."""
        if target_idx == self.active_idx:
            return False
        if not self.party[target_idx].is_alive:
            return False
        old = self.active.name
        self.active_idx = target_idx
        self.log.append(f"{old} → {self.active.name} 교체!")
        self._spend_turn()
        return True

    # ── 내부 ──────────────────────────────────────────────────

    def _spend_turn(self):
        """1턴 소모. 카운트다운이 0이 되면 적이 행동."""
        self._turns_left -= 1
        if self._turns_left <= 0:
            self._process_turn_start_effects()
            self._enemy_act()
            if self.phase != Phase.BATTLE_END:
                self._turns_left = self.monster.turn_interval

    def _process_turn_start_effects(self):
        self.active.process_turn_start(self.log)

    def _execute_action(self, action: Action):
        if action.damage_type is not None:
            hp_d, ar_d, mult = resolve_damage(
                self.active.attack, self.active.special,
                action.element, action.damage_type, action.power,
                self.monster,
            )
            actual_hp, actual_ar = self.monster.take_damage(hp_d, ar_d)
            msg = f"  [{action.name}]"
            if actual_ar:
                msg += f" 방어막 -{actual_ar}"
            if actual_hp:
                msg += f" HP -{actual_hp}"
            if mult > 1.0:
                msg += " ↑효과적!"
            elif mult < 1.0:
                msg += " ↓비효율..."
            self.log.append(msg)

        if action.effect_fn:
            action.effect_fn(self.active, self.monster, self, self.log)

        if not self.monster.is_alive:
            self.result = Result.PLAYER_WIN
            self.phase  = Phase.BATTLE_END
            self.log.append("✓ 승리!")

    def _enemy_act(self):
        if not self.monster.is_alive:
            return
        pattern = self.monster.consume_pattern()
        if pattern.is_defend:
            self.monster.is_defending = True
            self.log.append("◆ 허수아비 방어 태세!")
        else:
            self.monster.is_defending = False
            target = self.active
            hp_d, ar_d, mult = resolve_damage(
                self.monster.attack, self.monster.special,
                pattern.element, pattern.damage_type, pattern.power,
                target,
            )
            actual_hp, actual_ar = target.take_damage(hp_d, ar_d)
            msg = f"◆ 적 [{pattern.name}]"
            if actual_ar:
                msg += f" 방어막 -{actual_ar}"
            if actual_hp:
                msg += f" {target.name} HP -{actual_hp}"
            self.log.append(msg)

            if not target.is_alive:
                self.log.append(f"{target.name} 쓰러짐!")
                alive = self.alive_party_indices()
                if alive:
                    self.active_idx = alive[0]
                    self.log.append(f"{self.active.name}(으)로 자동 교체!")

        if not any(c.is_alive for c in self.party):
            self.result = Result.PLAYER_LOSE
            self.phase  = Phase.BATTLE_END
            self.log.append("✗ 패배...")
