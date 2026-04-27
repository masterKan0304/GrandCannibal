from __future__ import annotations
from typing import Callable, Optional
from core.types import ArmorType, Element


class StatusEffect:
    def __init__(
        self,
        name: str,
        element: Element,
        duration: int,
        on_turn_start: Optional[Callable[["Entity", list[str]], None]] = None,
    ):
        self.name = name
        self.element = element
        self.duration = duration
        self.on_turn_start = on_turn_start

    def tick(self) -> bool:
        """Decrement duration. Returns True if still active."""
        self.duration -= 1
        return self.duration > 0


class Entity:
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
        armor_type: ArmorType = ArmorType.NONE,
        armor_amount: int = 0,
    ):
        self.name = name
        self.element = element

        self.max_hp = hp
        self.current_hp = hp
        self.attack = attack
        self.defense = defense
        self.special = special
        self.resistance = resistance
        self.speed = speed

        self.armor_type = armor_type
        self.max_armor = armor_amount
        self.current_armor = armor_amount

        self.status_effects: list[StatusEffect] = []

    @property
    def is_alive(self) -> bool:
        return self.current_hp > 0

    def apply_status(self, effect: StatusEffect):
        for existing in self.status_effects:
            if existing.name == effect.name:
                existing.duration = max(existing.duration, effect.duration)
                return
        self.status_effects.append(effect)

    def extend_nature_buffs(self, turns: int):
        for eff in self.status_effects:
            if eff.element == Element.NATURE:
                eff.duration += turns

    def process_turn_start(self, log: list[str]):
        expired = []
        for eff in self.status_effects:
            if eff.on_turn_start:
                eff.on_turn_start(self, log)
            if not eff.tick():
                expired.append(eff)
                log.append(f"[{self.name}] {eff.name} 효과 종료.")
        for e in expired:
            self.status_effects.remove(e)

    def heal(self, amount: int) -> int:
        gained = min(amount, self.max_hp - self.current_hp)
        self.current_hp += gained
        return gained

    def take_damage(self, hp_dmg: int, armor_dmg: int = 0) -> tuple[int, int]:
        """Apply damage to armor then HP. Returns (actual_hp_dmg, actual_armor_dmg)."""
        actual_armor = 0
        if armor_dmg > 0 and self.current_armor > 0:
            actual_armor = min(armor_dmg, self.current_armor)
            self.current_armor -= actual_armor

        actual_hp = min(hp_dmg, self.current_hp)
        self.current_hp -= actual_hp
        return actual_hp, actual_armor
