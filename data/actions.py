"""엘란 행동 정의."""
from __future__ import annotations
from typing import TYPE_CHECKING
from core.action import Action
from core.entity import StatusEffect
from core.types import Element, DamageType

if TYPE_CHECKING:
    from core.entity import Entity
    from core.battle import Battle


# ── 무 속성 행동 ───────────────────────────────────────────────

BODY_SLAM = Action(
    name="몸통박치기",
    element=Element.NONE,
    cost=1,
    damage_type=DamageType.STRIKE,
    power=40,
    description="무 타일 1개: 40% 위력 타격.",
)

# ── 자연 속성 행동 ─────────────────────────────────────────────

LEAF_SLASH = Action(
    name="이파리 베기",
    element=Element.NATURE,
    cost=1,
    damage_type=DamageType.SLASH,
    power=40,
    description="자연 타일 1개: 40% 위력 참격.",
)


def _life_ground_fx(user: "Entity", target: "Entity",
                    battle: "Battle", log: list[str]):
    def _heal(entity, l: list[str]):
        gained = entity.heal(round(entity.max_hp * 0.10))
        l.append(f"  [생명의 땅] {entity.name} HP +{gained} 회복.")
    eff = StatusEffect(
        name="생명의 땅",
        element=Element.NATURE,
        duration=3,
        on_turn_start=_heal,
    )
    user.apply_status(eff)
    log.append(f"  [생명의 땅] {user.name}에게 적용! (3턴)")


LIFE_GROUND = Action(
    name="생명의 땅",
    element=Element.NATURE,
    cost=3,
    damage_type=None,
    power=0,
    description="자연 타일 3개: 3턴간 턴 시작 시 HP 10% 회복.",
    effect_fn=_life_ground_fx,
)

# ── 해양 속성 행동 ─────────────────────────────────────────────


def _wave_fx(user: "Entity", target: "Entity",
             battle: "Battle", log: list[str]):
    user.extend_nature_buffs(1)
    log.append(f"  [촉진의 물결] 자연 버프 +1턴 연장.")


WAVE = Action(
    name="촉진의 물결",
    element=Element.OCEAN,
    cost=2,
    damage_type=DamageType.SPECIAL,
    power=60,
    description="해양 타일 2개: 60% 위력 특수 + 자연 버프 1턴 연장.",
    effect_fn=_wave_fx,
)


# 엘란 전체 행동 목록
ELAN_ACTIONS: list[Action] = [BODY_SLAM, LEAF_SLASH, LIFE_GROUND, WAVE]
