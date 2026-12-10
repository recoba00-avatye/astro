"""v4: fill every element category up to 20 with archetypes drawn in that element's own particles & shapes."""
import math
import numpy as np
from registry import effect
from recipes import (TAU, rng, frames_of, shape, burst, pillar, spikes, nova, rain, aura_loop, cloud_loop, vortex_loop,
                     magic_circle, orbit_loop, bob_loop, projectile, puff_layer)
from kit import (sweep, dome_loop, beam, cone, cage, trap, wall, enchant_loop, orb_loop, paste, dim, radial_lines)

# name prefix, adjective, palettes, particle, icon, proj head, trail, rain item, rain impact, nova style, beam kind,
# wall kind, cone field group, smoke?, spike style, archetypes to add (in order)
EL = {
    "fire": dict(pre="fire", adj="화염", pal=["fire", "dark", "holy", "blood"], p="ember", icon="flame", head="fire", trail="flame",
                 rain="meteor", imp="boom", nova="jagged", beam="fire", wall="flame", field="M", smoke=True, spike="rock",
                 arch=["bolt", "slash", "boom", "shield", "enchant", "beam", "trap", "orbs", "circle", "mark"]),
    "ice": dict(pre="ice", adj="냉기", pal=["ice", "water", "mana", "holy"], p="plus", icon="snow", head="shard", trail="sparkle",
                rain="flake", imp="shatter", nova="ring", beam="plain", wall="ice", field="M", smoke=False, spike="ice",
                arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "field", "boom"]),
    "lightning": dict(pre="thunder", adj="뇌전", pal=["electric", "holy", "dark", "arcane"], p="plus", icon="bolt", head="bolt", trail="zap",
                      rain="bolt", imp="burst", nova="jagged", beam="zap", wall="light", field=None, smoke=False, spike="ice",
                      arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "mark", "prison", "wave"]),
    "water": dict(pre="water", adj="물", pal=["water", "ice", "mana", "poison"], p="bubble", icon="drop", head="orb", trail="wave",
                  rain="drop", imp="splash", nova="ring", beam="water", wall="flame", field="M", smoke=False, spike="ice",
                  arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "field", "aura", "rain", "orb"]),
    "earth": dict(pre="earth", adj="대지", pal=["earth", "rock", "gold", "nature"], p="dot2", icon="rock", head="rock", trail="smoke",
                  rain="meteor", imp="dust", nova="jagged", beam="plain", wall="rock", field="S", smoke=True, spike="rock",
                  arch=["bolt", "slash", "shield", "enchant", "breath", "trap", "orbs", "circle", "mark", "prison", "boom", "aura", "geyser", "blast"]),
    "wind": dict(pre="wind", adj="바람", pal=["wind", "steel", "nature", "holy"], p="dot", icon="swirl", head="blade", trail="wave",
                 rain="streak", imp="dust", nova="ring", beam="wave", wall="flame", field=None, smoke=False, spike="ice",
                 arch=["bolt", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "mark", "prison", "boom", "aura", "geyser", "blast"]),
    "dark": dict(pre="dark", adj="암흑", pal=["dark", "blood", "poison", "smoke"], p="dot2", icon="skull", head="skull", trail="smoke",
                 rain="streak", imp="burst", nova="jagged", beam="dark", wall="flame", field="M", smoke=True, spike="thorn",
                 arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "field", "boom", "aura"]),
    "holy": dict(pre="holy", adj="신성", pal=["holy", "gold", "heal", "steel"], p="plus", icon="star", head="orb", trail="sparkle",
                 rain="star", imp="burst", nova="ring", beam="holy", wall="light", field=None, smoke=False, spike="ice",
                 arch=["bolt", "slash", "shield", "enchant", "beam", "wall", "trap", "orbs", "circle", "mark", "prison", "boom", "wave"]),
    "poison": dict(pre="poison", adj="맹독", pal=["poison", "dark", "blood", "nature"], p="bubble", icon="skull", head="orb", trail="smoke",
                   rain="drop", imp="splash", nova="jagged", beam="poison", wall="flame", field="M", smoke=True, spike="thorn",
                   arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "mark", "boom", "aura", "rain", "geyser"]),
    "nature": dict(pre="nature", adj="자연", pal=["nature", "heal", "pink", "earth"], p="leaf", icon="leaf", head="leaf", trail="sparkle",
                   rain="leaf", imp="dust", nova="ring", beam="plain", wall="rock", field=None, smoke=False, spike="thorn",
                   arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "trap", "orbs", "circle", "mark", "boom", "aura", "rain", "wave"]),
    "arcane": dict(pre="arcane", adj="비전", pal=["arcane", "mana", "pink", "holy"], p="star", icon="rune1", head="orb", trail="sparkle",
                   rain="star", imp="burst", nova="ring", beam="arcane", wall="light", field="M", smoke=False, spike="ice",
                   arch=["bolt", "slash", "shield", "enchant", "beam", "breath", "wall", "orbs", "mark", "prison", "boom", "aura", "wave"]),
}

ARCH = {
    # key: (ko suffix, desc template, size, fps, loop, pivot, hit, anchor)
    "bolt": ("탄", "{a} 기운이 뭉친 탄환 (반복). 투사체 노드에 넣어 쏘기.", (32, 16), 14, True, (25, 8), -1, "projectile"),
    "slash": ("베기", "{a} 기운을 두른 초승달 베기. 칼날 뒤로 {a} 조각이 흩날림.", (64, 64), 24, False, (32, 32), 2, "center"),
    "shield": ("보호막 (반복)", "캐릭터를 감싸는 {a} 돔. 벌집 무늬 + 도는 빛.", (48, 48), 10, True, (24, 44), -1, "feet"),
    "enchant": ("무기 부여 (반복)", "무기에 {a} 기운이 깃듦. 칼날을 훑는 빛 + 떨어지는 조각.", (32, 32), 12, True, (16, 16), -1, "center"),
    "beam": ("광선", "{a} 광선이 오른쪽으로 일직선 발사 (기준점 = 발사 지점).", (128, 24), 18, False, (2, 12), 2, "center"),
    "breath": ("분사", "{a} 기운을 부채꼴로 내뿜음 (기준점 = 입·손).", (96, 48), 18, False, (4, 24), 3, "center"),
    "wall": ("장벽", "{a} 장벽이 왼쪽부터 차례로 솟았다 무너짐.", (96, 48), 16, False, (48, 42), 3, "area"),
    "trap": ("덫", "바닥 문양이 두 번 깜빡이다 {a} 폭발.", (32, 32), 16, False, (16, 24), 7, "feet"),
    "orbs": ("구슬 회전 (반복)", "몸 주위를 {a} 구슬 셋이 빙글빙글.", (48, 32), 10, True, (24, 16), -1, "center"),
    "circle": ("마법진", "발밑에 {a} 마법진이 그려지고 기운이 피어오름.", (64, 40), 14, False, (32, 26), 4, "feet"),
    "mark": ("표식 (반복)", "머리 위에 {a} 표식이 떠 있음. 대상 지정·약점.", (16, 24), 8, True, (8, 20), -1, "head"),
    "prison": ("감옥", "{a} 기둥이 둘러싸며 솟아 가두었다 부서짐.", (48, 48), 14, False, (24, 42), 3, "feet"),
    "boom": ("대폭발", "커다란 {a} 폭발 + 충격 링 + 파편.", (96, 96), 16, False, (48, 50), 1, "center"),
    "aura": ("오라 (반복)", "몸에서 {a} 기운이 피어오름. 강화·변신 상태.", (32, 48), 10, True, (16, 43), -1, "feet"),
    "field": ("장판 (반복)", "바닥에 깔린 {a} 지대. 밟으면 피해·둔화.", (64, 32), 8, True, (32, 22), -1, "area"),
    "rain": ("비", "범위에 {a} 비가 쏟아짐.", (96, 64), 18, False, (48, 54), 3, "area"),
    "geyser": ("분출", "발밑에서 {a} 기운이 기둥처럼 뿜어져 나옴.", (32, 64), 16, False, (16, 58), 2, "feet"),
    "blast": ("작렬", "{a} 조각이 사방으로 튀는 타격.", (48, 48), 20, False, (24, 24), 1, "center"),
    "wave": ("파동", "바닥을 따라 퍼지는 {a} 파동.", (64, 32), 18, False, (32, 24), 1, "feet"),
    "orb": ("구체 (반복)", "{a} 기운이 빨려 들며 맥동하는 구체. 차징·소환물.", (32, 32), 12, True, (16, 16), -1, "center"),
}


def _seed(el, k):
    return 900 + sorted(EL).index(el) * 40 + list(ARCH).index(k)


def big_boom(el, fl, pk, spark, s):
    from fx_attack import _explosion
    n = 16
    r = rng(s)
    if fl["smoke"]:
        ex = _explosion(96, 96, n, 1.5, s)
    else:
        ex = None
    fr = frames_of(96, 96, n)
    bits = [(r.uniform(0, TAU), r.uniform(2.2, 4.2)) for _ in range(22)]
    cx, cy = 48, 50
    for f, c in enumerate(fr):
        if ex is not None:
            paste(c, ex[f], 0, 0)
        else:
            if f == 0:
                c.put(c.disc(cx, cy, 16), "M", thr=0.03, lo=0, hi=1)
            elif f == 1:
                c.put(c.spiky(cx, cy, 16, 40, 12, .1, sharp=1.8), "M", thr=0.06, lo=0, hi=3, gamma=.8)
                c.put(c.disc(cx, cy, 18), "M", thr=0.03, lo=0, hi=0)
            elif f <= 7:
                k = (f - 1) / 6
                c.put(c.disc(cx, cy, 22 * (1 - k * .6)) * (1 - k), "M", thr=0.12, lo=1, hi=4, dither=.15)
                c.put(c.ring(cx, cy, 14 + k * 30, 3.4 * (1 - k * .6)), "M", thr=0.2, lo=min(3, f // 2), hi=5)
                if f in (2, 3):
                    c.put(c.star(cx, cy, 34, 34, 2.4, .2), "M", thr=0.2, lo=0, hi=2)
        if 1 <= f <= 13:
            for (a, sp) in bits:
                t = (f - 1) / 12
                d = sp * (f - 0.5) * 3.2 * (1 - t * .3)
                shape(c, pk if (int(a * 10) % 2 or pk in ("plus", "star")) else spark, cx + math.cos(a) * d, cy + math.sin(a) * d * .85 + t * t * 14, t, "M", 0,
                      math.cos(a) * 3, math.sin(a) * 3)
        if f in (2, 4):
            c.put(c.ring(cx, cy + 10, 20 + f * 6, 1.6, .35), "M", thr=0.3, lo=f // 2, hi=5)
    return fr


def build(el, k):
    fl = EL[el]
    s = _seed(el, k)
    p = fl["p"]
    pk = p if p in ("star", "plus", "dot", "ember", "bubble", "leaf", "dot2", "snow") else "dot"
    spark = p if p in ("star", "plus", "dot") and el != "wind" else "streak"
    if k == "bolt":
        return projectile(32, 16, 6, head=fl["head"], trail=fl["trail"], seed=s, head_r=4.0 if fl["head"] != "rock" else 3.6)
    if k == "slash":
        fr = sweep(64, 64, 10, R=24, a0=-2.5, a1=.8, wmax=8, sparks=7, spark_kind=spark if spark != "streak" else "streak", seed=s)
        r = rng(s)
        bits = [(r.uniform(-2.5, .8), r.uniform(18, 30), r.uniform(-.5, .5), r.uniform(.6, 1.4)) for _ in range(10)]
        for f, c in enumerate(fr):
            if 2 <= f <= 8:
                for (a, rad, dr, sp) in bits:
                    t = (f - 2) / 6
                    if a < -2.5 + 3.3 * min(1, (f - 1) / 3):
                        x = 32 + math.cos(a) * (rad + t * 6 * sp); y = 32 + math.sin(a) * (rad + t * 6 * sp) - t * 3
                        shape(c, pk, x, y, t, "M", 1)
        return fr
    if k == "shield":
        return dome_loop(48, 48, 8, cx=24, gy=44, r=20, kind=pk, seed=s)
    if k == "enchant":
        return enchant_loop(32, 32, 8, kind=pk, seed=s, fire=el in ("fire", "dark", "poison"))
    if k == "beam":
        return beam(128, 24, 10, y=12, x0=2, w=4.0 if el not in ("lightning",) else 3.0, kind=fl["beam"], seed=s)
    if k == "breath":
        return cone(96, 48, 12, x0=4, y=24, kind=pk if el != "wind" else "streak", field=fl["field"] or "M", seed=s, count=42,
                    spread=.38 if el != "earth" else .5)
    if k == "wall":
        return wall(96, 48, 14, gy=42, kind=fl["wall"], seed=s, sway=.6 if fl["wall"] == "flame" else 0, segs=7)
    if k == "trap":
        return trap(32, 32, 14, cx=16, gy=24, kind=spark, seed=s)
    if k == "orbs":
        return orbit_loop(48, 32, 8, cx=24, cy=16, rx=15, ry=5, count=3, icon=fl["icon"], seed=s)
    if k == "circle":
        fr = magic_circle(64, 40, 14, cx=32, cy=26, r=24, sides=5 if el != "arcane" else 6, runes=6, seed=s)
        au = aura_loop(64, 40, 14, cx=32, ground=26, body_w=14, height=22, kind=pk, count=10, base=False, seed=s)
        for f, c in enumerate(fr):
            if 3 <= f <= 11:
                paste(c, au[f], 0, 0)
        return fr
    if k == "mark":
        fr = bob_loop(16, 24, 8, cx=8, cy=10, icon=fl["icon"], amp=1.2)
        for f, c in enumerate(fr):
            c.put(c.ring(8, 19, 4 + .6 * math.sin(TAU * f / 8), .9, .4), "M", thr=0.3, lo=1, hi=4)
        return fr
    if k == "prison":
        fr = cage(48, 48, 14, cx=24, gy=42, kind="dark" if el == "dark" else "rock", seed=s, lock=el in ("holy", "arcane"))
        au = aura_loop(48, 48, 14, cx=24, ground=42, body_w=10, height=26, kind=pk, count=8, base=False, seed=s)
        for f, c in enumerate(fr):
            if 2 <= f <= 10:
                paste(c, au[f], 0, 0)
        return fr
    if k == "boom":
        return big_boom(el, fl, pk, spark, s)
    if k == "aura":
        return aura_loop(32, 48, 8, cx=16, ground=43, body_w=9, height=34, kind=pk, count=14, glow=.35, sides=el in ("arcane", "holy", "lightning"), seed=s)
    if k == "field":
        if el == "ice":
            fr = frames_of(64, 32, 8)
            r = rng(s)
            cr = [(r.uniform(6, 58), r.uniform(16, 28), r.random()) for _ in range(9)]
            for f, c in enumerate(fr):
                c.put(c.disc(32, 22, 29, .3) * .9, "M", thr=0.25, lo=3, hi=4)
                c.put(c.ring(32, 22, 29, 1.2, .3), "M", thr=0.25, lo=1, hi=3)
                for (x, y, ph) in cr:
                    a = (ph + f / 8) % 1
                    c.dot(x, y, "M", 0 if a < .2 else 2)
                    if a < .2:
                        c.sparkle(x, y, 1, "M", 0)
            return fr
        return cloud_loop(64, 32, 8, cx=32, cy=20, rx=28, ry=7, grp=fl["field"] if fl["field"] else "M", fire=el == "fire", bubbles=7,
                          b_kind=pk, seed=s, ground=True, lo=0 if el == "fire" else 2)
    if k == "rain":
        return rain(96, 64, 16, ground=54, count=16, kind=fl["rain"], angle=.25, fall=30, fall_frames=3, impact=fl["imp"], seed=s, spread=80,
                    item_size=1.3, impact_r=5)
    if k == "geyser":
        return pillar(32, 64, 14, ground=58, width=6.5, rise=2, hold=6, wobble=1.2 if el in ("wind", "poison") else .4, p_kind=pk,
                      particles=12, rings=2 if el == "wind" else 0, seed=s, top="round" if el != "earth" else "flat")
    if k == "blast":
        fr = burst(48, 48, 10, flash=5, star=13, ring=(6, 18), sparks=6, spark_kind=spark, debris=8 if el == "earth" else 0, sparkles=3, seed=s,
                   shape_kind="spiky" if fl["nova"] == "jagged" else "star", smoke=4 if fl["smoke"] else 0)
        r = rng(s)
        bits = [(r.uniform(0, TAU), r.uniform(2.2, 3.4)) for _ in range(8)]
        for f, c in enumerate(fr):
            if 1 <= f <= 8:
                for (a, sp) in bits:
                    t = (f - 1) / 7
                    shape(c, pk, 24 + math.cos(a) * sp * f * 2, 24 + math.sin(a) * sp * f * 2 + t * t * 5, t, "M", 1)
        return fr
    if k == "wave":
        return nova(64, 32, 10, cx=32, cy=24, r_max=30, sy=.36, th=2.6, style=fl["nova"], p_kind=pk, particles=12, seed=s,
                    spikes_n=8 if el in ("lightning", "holy") else 0)
    if k == "orb":
        return orb_loop(32, 32, 8, r=6.5, kind=pk, seed=s)
    raise KeyError(k)


def _register(el, k):
    fl = EL[el]
    ko_suf, desc, size, fps, loop, pivot, hit, anchor = ARCH[k]
    name = f"{fl['pre']}_{k}"
    tags = ["shake"] if k == "boom" else []

    @effect(name, el, size, fps, f"{fl['adj']} {ko_suf}", desc.format(a=fl["adj"]), fl["pal"], loop=loop, pivot=pivot, hit=hit,
            anchor=anchor, tags=tags)
    def _fn():
        return build(el, k)


for _el, _fl in EL.items():
    for _k in _fl["arch"]:
        _register(_el, _k)
