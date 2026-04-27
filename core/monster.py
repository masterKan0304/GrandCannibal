from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from core.entity import Entity
from core.types import ArmorType, Element, DamageType


@dataclass
class Pattern:
    name: str
    element: Element
    damage_type: Optional[DamageType]   # None = 방어
    power: int
    is_defend: bool = False

    @staticmethod
    def make_defend(name: str = "방어") -> "Pattern":
        return Pattern(name=name, element=Element.NONE,
                       damage_type=None, power=0, is_defend=True)


class Monster(Entity):
    def __init__(
        self,
        name: str,
        element: Element,
        hp: int,
        attack: int,
        defense: int,
        special: int,
        resistance: int,
        speed: int,
        turn_interval: int = 3,         # 몇 턴마다 행동하는가
        patterns: list[Pattern] | None = None,
        armor_type: ArmorType = ArmorType.NONE,
        armor_amount: int = 0,
    ):
        super().__init__(name, element, hp, attack, defense, special, resistance, speed,
                         armor_type, armor_amount)
        self.turn_interval = turn_interval
        self.patterns: list[Pattern] = patterns or []
        self._pattern_idx: int = 0
        self.is_defending: bool = False

    def peek_next_pattern(self) -> Pattern:
        return self.patterns[self._pattern_idx % len(self.patterns)]

    def consume_pattern(self) -> Pattern:
        p = self.peek_next_pattern()
        self._pattern_idx += 1
        return p
