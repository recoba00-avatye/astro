"""Effect registry shared by every fx_*.py module."""
EFFECTS = {}

CATEGORIES = [
    ("attack", "공격·타격"), ("fire", "불"), ("ice", "얼음"), ("lightning", "번개"),
    ("water", "물"), ("earth", "땅"), ("wind", "바람"), ("dark", "어둠"), ("holy", "신성"),
    ("poison", "독"), ("nature", "자연"), ("arcane", "비전"), ("dot", "도트 데미지"),
    ("cc", "상태이상"), ("buff", "버프·디버프"), ("heal", "회복"), ("aoe", "광역 마법"),
    ("projectile", "투사체"), ("arrow", "활"), ("gun", "총"),
    ("spear", "창"), ("blunt", "도끼·둔기"), ("dagger", "단검·암살"), ("fist", "격투"), ("staff", "지팡이·완드"),
    ("scythe", "낫·채찍"), ("throw", "투척"),
    ("cast", "시전·차징"), ("move", "이동"), ("reward", "보상"), ("ui", "UI·글자"),
    ("death", "소멸"),
]
CAT_KO = dict(CATEGORIES)

# anchor: where a game / the skill graph places the pivot on a character
#   center = body centre, feet = ground under the character, head = above the head,
#   area = ground centre of an area (AoE), projectile = moving head, screen = anywhere
ANCHORS = ("center", "feet", "head", "area", "projectile", "screen")


def effect(name, cat, size, fps, ko, desc, variants, loop=False, pivot=None, hit=0, anchor="center", tags=()):
    assert cat in CAT_KO, cat
    assert anchor in ANCHORS, anchor
    assert name not in EFFECTS, "duplicate " + name

    def deco(fn):
        w, h = size
        EFFECTS[name] = dict(fn=fn, cat=cat, size=size, fps=fps, ko=ko, desc=desc, variants=list(variants),
                             loop=loop, pivot=pivot or (w // 2, h // 2), hit=hit, anchor=anchor, tags=list(tags))
        return fn
    return deco
