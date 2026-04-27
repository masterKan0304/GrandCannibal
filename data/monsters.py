from core.monster import Monster, Pattern
from core.types import Element, DamageType, ArmorType


def make_scarecrow(stage: int = 1) -> Monster:
    """허수아비 — 무 속성, 갑각 보유, 3턴마다 행동."""
    scale = 1.0 + (stage - 1) * 0.2
    patterns = [
        Pattern(name="타격",     element=Element.NONE, damage_type=DamageType.STRIKE,  power=40),
        Pattern(name="특수 공격", element=Element.NONE, damage_type=DamageType.SPECIAL, power=40),
        Pattern.make_defend("방어"),
    ]
    m = Monster(
        name="허수아비",
        element=Element.NONE,
        hp=int(300 * scale),
        attack=int(55 * scale),
        defense=int(45 * scale),
        special=int(55 * scale),
        resistance=int(45 * scale),
        speed=40,
        turn_interval=3,
        patterns=patterns,
        armor_type=ArmorType.CARAPACE,
        armor_amount=int(80 * scale),
    )
    m.sprite_name = "Elran"   # 임시: Elran_Front 사용
    return m
