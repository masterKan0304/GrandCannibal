from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Optional, TYPE_CHECKING
from core.types import Element, DamageType

if TYPE_CHECKING:
    from core.entity import Entity
    from core.battle import Battle


EffectFn = Callable[["Entity", "Entity", "Battle"], None]


@dataclass
class Skill:
    name: str
    element: Element
    damage_type: Optional[DamageType]   # None = utility / heal
    mana_cost: int
    cooldown_max: int                   # 0 = no cooldown
    power: int                          # % of attack/special stat
    description: str
    effect_fn: Optional[EffectFn] = field(default=None, repr=False)

    # runtime state (not part of template)
    _cooldown: int = field(default=0, init=False, repr=False)

    @property
    def cooldown(self) -> int:
        return self._cooldown

    def is_ready(self, current_mana: int) -> bool:
        return self._cooldown == 0 and current_mana >= self.mana_cost

    def on_use(self):
        self._cooldown = self.cooldown_max

    def tick(self):
        if self._cooldown > 0:
            self._cooldown -= 1

    def copy(self) -> "Skill":
        s = Skill(
            name=self.name,
            element=self.element,
            damage_type=self.damage_type,
            mana_cost=self.mana_cost,
            cooldown_max=self.cooldown_max,
            power=self.power,
            description=self.description,
            effect_fn=self.effect_fn,
        )
        return s
