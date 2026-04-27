from enum import Enum


class Element(Enum):
    FIRE   = "화염"
    OCEAN  = "해양"
    NATURE = "자연"
    COLD   = "냉기"
    EARTH  = "대지"
    LIGHT  = "광휘"
    DARK   = "칠흑"
    NONE   = "무"


class DamageType(Enum):
    SLASH   = "참격"
    STRIKE  = "타격"
    SPECIAL = "특수"


class ArmorType(Enum):
    SKIN      = "외피"
    CARAPACE  = "갑각"
    NONE      = "없음"


# 1.5 = effective, 0.667 = not effective, 1.0 = neutral
_CHART: dict[Element, dict[Element, float]] = {
    Element.FIRE:   {Element.NATURE: 1.5, Element.COLD:   1.5,
                     Element.OCEAN:  0.667, Element.EARTH: 0.667},
    Element.OCEAN:  {Element.FIRE:   1.5, Element.EARTH:  1.5,
                     Element.NATURE: 0.667, Element.COLD:  0.667},
    Element.NATURE: {Element.OCEAN:  1.5, Element.EARTH:  1.5,
                     Element.FIRE:   0.667, Element.COLD:  0.667},
    Element.COLD:   {Element.OCEAN:  1.5, Element.NATURE: 1.5,
                     Element.FIRE:   0.667, Element.EARTH: 0.667},
    Element.EARTH:  {Element.FIRE:   1.5, Element.COLD:   1.5,
                     Element.OCEAN:  0.667, Element.NATURE: 0.667},
    Element.LIGHT:  {Element.DARK:   1.5},
    Element.DARK:   {Element.LIGHT:  1.5},
    Element.NONE:   {},
}


def get_type_mult(attack_elem: Element, defend_elem: Element) -> float:
    return _CHART.get(attack_elem, {}).get(defend_elem, 1.0)
