from __future__ import annotations
from core.entity import Entity
from core.action import Action
from core.types import ArmorType, Element


class Cannibal(Entity):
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
        actions: list[Action] | None = None,
        armor_type: ArmorType = ArmorType.NONE,
        armor_amount: int = 0,
    ):
        super().__init__(name, element, hp, attack, defense, special, resistance, speed,
                         armor_type, armor_amount)
        self.actions: list[Action] = actions or []

    @property
    def tile_elements(self) -> list[Element]:
        """타일 풀에 포함될 속성 목록 (actions에서 자동 도출, 순서 유지)."""
        seen: set[Element] = set()
        result: list[Element] = []
        for a in self.actions:
            if a.element not in seen:
                seen.add(a.element)
                result.append(a.element)
        return result

    def resolve_tiles(self, element: Element, count: int) -> list[tuple[Action, int]]:
        """
        타일 count개 사용 시 발동되는 행동 목록 반환.
        높은 코스트 우선 greedy 방식.
        Returns list of (action, times_fired).
        """
        available = sorted(
            [a for a in self.actions if a.element == element],
            key=lambda a: -a.cost,
        )
        result: list[tuple[Action, int]] = []
        remaining = count
        for action in available:
            if remaining <= 0:
                break
            times = remaining // action.cost
            if times > 0:
                remaining -= times * action.cost
                result.append((action, times))
        return result
