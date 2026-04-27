from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Optional, TYPE_CHECKING
from core.types import Element, DamageType

if TYPE_CHECKING:
    from core.entity import Entity
    from core.battle import Battle

EffectFn = Callable[["Entity", "Entity", "Battle", list[str]], None]


@dataclass
class Action:
    name: str
    element: Element        # 소모할 타일 속성
    cost: int               # 필요한 타일 개수
    damage_type: Optional[DamageType]
    power: int              # 공격/특수 스탯의 %
    description: str
    effect_fn: Optional[EffectFn] = field(default=None, repr=False)

    def copy(self) -> "Action":
        return Action(
            name=self.name,
            element=self.element,
            cost=self.cost,
            damage_type=self.damage_type,
            power=self.power,
            description=self.description,
            effect_fn=self.effect_fn,
        )
