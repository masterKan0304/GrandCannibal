from core.cannibal import Cannibal
from core.types import Element, ArmorType
from data.actions import ELAN_ACTIONS


def make_elan(slot: int = 1) -> Cannibal:
    """엘란 — 자연 속성 / 타일: 무·자연·해양 / 외피·갑각 없음."""
    return Cannibal(
        name="엘란" if slot == 1 else "엘란②",
        element=Element.NATURE,
        hp=200,
        attack=60,
        defense=50,
        special=55,
        resistance=50,
        speed=65,
        actions=[a.copy() for a in ELAN_ACTIONS],
        armor_type=ArmorType.NONE,
        armor_amount=0,
    )
