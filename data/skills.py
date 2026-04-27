"""엘란 스킬 정의."""
from __future__ import annotations
from typing import TYPE_CHECKING
from core.skill import Skill
from core.entity import StatusEffect
from core.types import Element, DamageType

if TYPE_CHECKING:
    from core.entity import Entity
    from core.battle import Battle


# ── 이파리 베기 ────────────────────────────────────────────────
LEAF_SLASH = Skill(
    name="이파리 베기",
    element=Element.NATURE,
    damage_type=DamageType.SLASH,
    mana_cost=10,
    cooldown_max=0,
    power=40,
    description="40% 위력의 자연 속성 참격 피해.",
)

# ── 몸통박치기 ─────────────────────────────────────────────────
BODY_SLAM = Skill(
    name="몸통박치기",
    element=Element.NONE,
    damage_type=DamageType.STRIKE,
    mana_cost=10,
    cooldown_max=0,
    power=40,
    description="40% 위력의 무 속성 타격 피해.",
)


# ── 생명의 땅 ──────────────────────────────────────────────────
def _life_ground_effect(user: "Entity", target: "Entity", battle: "Battle"):
    def _heal(entity, log: list[str]):
        amount = round(entity.max_hp * 0.10)
        healed = entity.heal(amount)
        log.append(f"[생명의 땅] {entity.name} HP +{healed} 회복.")

    eff = StatusEffect(
        name="생명의 땅",
        element=Element.NATURE,
        duration=3,
        on_turn_start=_heal,
    )
    user.apply_status(eff)
    battle.log.append(f"{user.name}에게 생명의 땅 효과! (3턴)")


LIFE_GROUND = Skill(
    name="생명의 땅",
    element=Element.NATURE,
    damage_type=None,
    mana_cost=20,
    cooldown_max=2,
    power=0,
    description="3턴간 턴 시작 시 전투 중 캐니벌 HP 10% 회복.",
    effect_fn=_life_ground_effect,
)


# ── 촉진의 물결 ────────────────────────────────────────────────
def _wave_effect(user: "Entity", target: "Entity", battle: "Battle"):
    user.extend_nature_buffs(1)
    battle.log.append(f"{user.name}의 자연 속성 버프 지속 턴 +1.")


WAVE = Skill(
    name="촉진의 물결",
    element=Element.OCEAN,
    damage_type=DamageType.SPECIAL,
    mana_cost=30,
    cooldown_max=1,
    power=60,
    description="60% 위력의 해양 속성 특수 피해 + 자연 버프 1턴 연장.",
    effect_fn=_wave_effect,
)


# 스킬 목록 (순서 = 슬롯 순서)
ELAN_SKILLS: list[Skill] = [LEAF_SLASH, BODY_SLAM, LIFE_GROUND, WAVE]
