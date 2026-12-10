"""Status effects: DoT, crowd control, buffs / debuffs, healing."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import (TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs, pillar, nova, aura_loop,
                     tick_pop, cloud_loop, orbit_loop, bob_loop, rise_icons_loop, magic_circle)
from fx_elements import paste, convex, shade_fill, flame_field, bolt_points, draw_bolt

SW, SH, SG = 32, 48, 44  # body-status canvas, ground line


# ================================================================== DoT (status loop + tick)
@effect("burn_status", "dot", (SW, SH), 14, "화상 (지속)", "몸에 붙은 불길이 일렁임 (반복). 화상 상태 동안 켜두세요.", ["fire", "dark", "ice"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def burn_status():
    nz = Noise(201, 32, 8)
    fr = aura_loop(SW, SH, 8, ground=SG, body_w=8, height=34, kind="ember", count=8, base=False, seed=201)
    for f, c in enumerate(fr):
        for (x, base, h) in ((10, 42, 13), (22, 40, 12), (16, 30, 10), (9, 24, 7), (23, 22, 8)):
            c.put(flame_field(c, x - 4, x + 4, base, h, f, 8, nz), "M", thr=0.25, lo=0, hi=5)
    return fr


@effect("burn_tick", "dot", (32, 32), 18, "화상 피해", "화상 틱마다 한 번: 불꽃이 확 튐.", ["fire", "dark", "ice"], hit=0)
def burn_tick():
    return tick_pop(32, 32, 8, 16, 18, kind="flame", count=5, sp=(1.2, 2.0), g=-.05, flash_r=4.5, seed=202)


@effect("poison_status", "dot", (SW, SH), 10, "중독 (지속)", "몸 주위로 독 거품이 올라옴 (반복). 중독 상태.", ["poison", "dark", "nature"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def poison_status():
    fr = aura_loop(SW, SH, 10, ground=SG, body_w=9, height=30, kind="bubble", count=7, base=True, seed=203, sway=1.2)
    for f, c in enumerate(fr):
        for i, x in enumerate((10, 22)):
            ph = (f / 10 + i * .5) % 1
            c.icon("drop", x, 14 + ph * 24, dim=int(ph * 3))
    return fr


@effect("poison_tick", "dot", (32, 32), 18, "중독 피해", "중독 틱마다: 독방울이 퍽.", ["poison", "dark", "nature"], hit=0)
def poison_tick():
    return tick_pop(32, 32, 8, 16, 18, kind="bubble", count=6, sp=(1.0, 1.8), g=.05, flash_r=4.5, seed=204)


@effect("bleed_status", "dot", (SW, SH), 12, "출혈 (지속)", "핏방울이 뚝뚝 떨어짐 (반복). 출혈 상태.", ["blood", "dark", "poison"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def bleed_status():
    fr = frames_of(SW, SH, 12)
    drops = [(9, 0.0), (20, .33), (14, .66), (24, .15)]
    for f, c in enumerate(fr):
        for (x, p0) in drops:
            ph = (p0 + f / 12) % 1
            if ph < .75:
                c.icon("drop", x, 14 + ph / .75 * 26, dim=0 if ph < .5 else 1)
            else:
                k = (ph - .75) / .25
                c.put(c.ring(x, SG, 1.5 + k * 3, 1.6, .4), "M", thr=0.3, lo=2 + int(k * 2), hi=5)
        c.put(c.disc(16, SG, 10, .3), "M", thr=0.4, lo=4, hi=5, under=True)
    return fr


@effect("bleed_tick", "dot", (32, 32), 18, "출혈 피해", "출혈 틱마다: 핏방울이 튐.", ["blood", "dark", "poison"], hit=0)
def bleed_tick():
    return tick_pop(32, 32, 9, 16, 16, kind="drop", count=6, sp=(1.4, 2.4), g=.35, flash_r=4, seed=206)


@effect("curse_status", "dot", (SW, SH), 10, "저주 (지속)", "검은 기운이 피어오르고 해골이 떠 있음 (반복). 저주 상태.", ["dark", "blood", "poison"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def curse_status():
    fr = frames_of(SW, SH, 10)
    for f, c in enumerate(fr):
        bl = []
        for i in range(5):
            ph = (f / 10 + i / 5) % 1
            bl.append((8 + i * 4 + math.sin(ph * TAU + i) * 2, SG - 4 - ph * 30, 3.2 * (1 - ph * .6)))
        puff_layer(c, bl, "S", seed=207, lo=1)
        c.icon("skull", 16, 8 + (1 if f in (3, 4, 5, 6) else 0))
    return fr


@effect("curse_tick", "dot", (32, 32), 16, "저주 피해", "저주 틱마다: 해골이 번쩍 떠오름.", ["dark", "blood", "poison"], hit=0)
def curse_tick():
    return tick_pop(32, 32, 9, 16, 20, kind="dot2", count=6, sp=(1, 1.8), g=-.05, flash_r=4.5, seed=208, icon="skull")


@effect("shock_status", "dot", (SW, SH), 16, "감전 (지속)", "몸에서 전기가 지지직 튐 (반복). 감전 상태.", ["electric", "arcane", "dark"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def shock_status():
    fr = frames_of(SW, SH, 6)
    for f, c in enumerate(fr):
        r = rng(2090 + f)
        for i in range(3):
            x = r.uniform(6, 26); y = r.uniform(12, 40)
            draw_bolt(c, bolt_points(x, y, x + r.uniform(-8, 8), y + r.uniform(-9, 9), 4, 2, r), 0, 2, thick=True)
        for i in range(3):
            c.dot(r.uniform(4, 28), r.uniform(8, 42), "M", 1)
    return fr


@effect("shock_tick", "dot", (32, 32), 22, "감전 피해", "감전 틱마다: 찌릿.", ["electric", "arcane", "dark"], hit=0)
def shock_tick():
    fr = tick_pop(32, 32, 7, 16, 16, kind="dot", count=0, flash_r=4, seed=210)
    for f, c in enumerate(fr):
        r = rng(2100 + f)
        if f < 4:
            for i in range(3):
                a = r.uniform(0, TAU)
                draw_bolt(c, bolt_points(16, 16, 16 + math.cos(a) * (7 + f * 2), 16 + math.sin(a) * (7 + f * 2), 3, 2, r), f, 4, thick=False)
    return fr


@effect("frostbite_status", "dot", (SW, SH), 10, "동상 (지속)", "몸에 서리가 끼고 얼음 조각이 반짝 (반복). 동상·둔화.", ["ice", "water", "arcane"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def frostbite_status():
    fr = aura_loop(SW, SH, 10, ground=SG, body_w=9, height=34, kind="snow", count=4, rise=False, base=True, seed=211)
    for f, c in enumerate(fr):
        for (x, y) in ((7, 30), (24, 22), (10, 16), (22, 36)):
            tw = (f + x) % 10
            if tw < 3:
                c.sparkle(x, y, [1, 2, 1][tw], "M", 0)
            else:
                c.dot(x, y, "M", 2)
        c.put(c.disc(16, SG, 11, .3), "M", thr=0.3, lo=1, hi=3, under=True)
    return fr


@effect("frostbite_tick", "dot", (32, 32), 20, "동상 피해", "동상 틱마다: 얼음 조각이 깨져 튐.", ["ice", "water", "arcane"], hit=0)
def frostbite_tick():
    return burst(32, 32, 7, flash=3.5, star=9, star_w=1.4, ring=(4, 11), sparks=7, spark_g=.25, spark_sp=(1.6, 2.6), seed=212)


@effect("acid_status", "dot", (SW, SH), 12, "부식 (지속)", "산이 흘러내리며 치익 연기 (반복). 방어력 감소·부식.", ["poison", "fire", "dark"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def acid_status():
    fr = frames_of(SW, SH, 12)
    for f, c in enumerate(fr):
        for i, x in enumerate((8, 15, 23)):
            ph = (f / 12 + i / 3) % 1
            L = int(4 + ph * 18)
            c.line(x, 14 + i * 3, x, 14 + i * 3 + L, "M", 2, 4)
            c.dot(x, 14 + i * 3 + L + 1, "M", 1)
        bl = []
        for i in range(3):
            ph = (f / 12 + i / 3) % 1
            bl.append((9 + i * 7, 16 - ph * 12, 1.5 + ph * 2.5))
        puff_layer(c, bl, "S", dissolve=0, seed=213)
    return fr


@effect("acid_tick", "dot", (32, 32), 18, "부식 피해", "부식 틱마다: 산 방울 + 연기.", ["poison", "fire", "dark"], hit=0)
def acid_tick():
    fr = tick_pop(32, 32, 9, 16, 18, kind="dot2", count=6, sp=(1.2, 2.2), g=.3, flash_r=4, seed=214)
    for f, c in enumerate(fr):
        if 2 <= f:
            k = (f - 2) / 6
            puff_layer(c, [(14, 14 - k * 8, 1.5 + k * 2), (19, 12 - k * 8, 1.5 + k * 2)], "S", dissolve=k * .8, seed=f)
    return fr


# ================================================================== CROWD CONTROL
@effect("stun", "cc", (32, 16), 12, "기절", "머리 위에서 별이 빙글빙글 (반복).", ["gold", "holy", "electric"], pivot=(16, 9), hit=-1, anchor="head", loop=True)
def stun():
    return orbit_loop(32, 16, 8, 16, 8, rx=11, ry=3.5, count=3, icon="star")


@effect("sleep", "cc", (32, 32), 8, "수면", "Z 가 하나씩 떠오름 (반복).", ["mana", "arcane", "holy"], pivot=(12, 28), hit=-1, anchor="head", loop=True)
def sleep():
    return rise_icons_loop(32, 32, 12, 12, 28, icon="z", count=3, dx=10, dy=-22)


@effect("silence", "cc", (32, 24), 10, "침묵", "머리 위 자물쇠가 흔들림 (반복). 스킬 봉인.", ["arcane", "blood", "smoke"], pivot=(16, 14), hit=-1, anchor="head", loop=True)
def silence():
    fr = bob_loop(32, 24, 8, 16, 12, icon="lock", amp=1.2, sparkle=False)
    for f, c in enumerate(fr):
        c.put(c.ring(16, 13, 9, 1.3), "M", thr=0.35, lo=2, hi=4)
        c.line(9, 6, 23, 20, "M", 2, 2)
    return fr


@effect("confuse", "cc", (32, 24), 10, "혼란", "머리 위로 물음표와 소용돌이가 빙빙 (반복).", ["arcane", "pink", "gold"], pivot=(16, 14), hit=-1, anchor="head", loop=True)
def confuse():
    fr = orbit_loop(32, 24, 8, 16, 14, rx=10, ry=3, count=2, icon="swirl", spin=1)
    for f, c in enumerate(fr):
        c.icon("question", 16, 6 + (1 if f in (2, 3, 4) else 0))
    return fr


@effect("charm", "cc", (32, 32), 10, "매혹", "하트가 몽글몽글 떠오름 (반복).", ["pink", "blood", "arcane"], pivot=(14, 28), hit=-1, anchor="head", loop=True)
def charm():
    return rise_icons_loop(32, 32, 12, 14, 28, icon="heart", count=3, dx=6, dy=-20)


@effect("fear", "cc", (32, 24), 12, "공포", "식은땀이 흐르고 몸서리 선이 떨림 (반복).", ["dark", "mana", "smoke"], pivot=(16, 16), hit=-1, anchor="head", loop=True)
def fear():
    fr = frames_of(32, 24, 8)
    for f, c in enumerate(fr):
        jit = 1 if f % 2 else -1
        for i, x in enumerate((8, 24)):
            for j in range(3):
                y = 6 + j * 4
                c.line(x + jit * (1 if j % 2 else -1), y, x - jit * (1 if j % 2 else -1), y + 3, "M", 2, 3)
        for i, (x, p0) in enumerate(((13, 0), (20, .5))):
            ph = (p0 + f / 8) % 1
            c.icon("drop", x, 8 + ph * 12, dim=int(ph * 3))
    return fr


@effect("slow", "cc", (32, 32), 8, "둔화", "시계와 아래 화살표가 천천히 가라앉음 (반복). 이동·공격 속도 감소.", ["mana", "ice", "smoke"],
        pivot=(16, 20), hit=-1, anchor="head", loop=True)
def slow():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        c.icon("clock", 16, 10)
        for i, x in enumerate((7, 25)):
            ph = (f / 8 + i * .5) % 1
            c.icon("arrow_down", x, 12 + ph * 12, dim=int(ph * 3))
    return fr


@effect("blind", "cc", (32, 24), 10, "실명", "머리를 덮는 먹구름 (반복). 명중률 감소.", ["smoke", "dark", "poison"], pivot=(16, 14), hit=-1, anchor="head", loop=True)
def blind():
    fr = cloud_loop(32, 24, 8, 16, 13, 14, 8, grp="S", bubbles=0, seed=227, dens=1.1, lo=1)
    return fr


@effect("taunt", "cc", (24, 24), 10, "도발", "머리 옆에 빨간 화남 표시가 꿈틀 (반복).", ["blood", "fire", "gold"], pivot=(12, 14), hit=-1, anchor="head", loop=True)
def taunt():
    fr = frames_of(24, 24, 6)
    for f, c in enumerate(fr):
        s = 1 if f in (1, 2, 4) else 0
        c.icon("anger", 12 + (1 if f == 2 else 0), 12, scale=2 if s else 1)
    return fr


@effect("petrify", "cc", (32, 48), 12, "석화", "발부터 돌로 굳어 올라감 → 잠시 뒤 깨짐.", ["rock", "earth", "dark"], pivot=(16, 45), hit=4, anchor="feet")
def petrify():
    r = rng(230)
    nz = Noise(230)
    fr = frames_of(32, 48, 14)
    bits = []
    for f, c in enumerate(fr):
        if f < 10:
            top = 45 - min(40, (f + 1) * 9)
            m = convex(c, [(5, 45), (27, 45), (26, top + 4), (22, top), (10, top), (6, top + 4)])
            val = np.where(m, .4 + .6 * nz(c.X / 3, c.Y / 3), 0)
            c.put(val, "M", thr=0.1, lo=2, hi=4)
            pad = np.pad(m, 1)
            border = m & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
            c.code[border] = 6
            for (x0, y0) in ((10, 40), (20, 30), (13, 22)):
                if y0 > top + 2:
                    c.line(x0, y0, x0 + 3, y0 - 4, "M", 5, 5)
        if f == 10:
            for _ in range(16):
                bits.append(Particle(r.uniform(6, 26), r.uniform(6, 44), r.uniform(-1.6, 1.6), r.uniform(-2, 0), int(r.integers(3, 5)), g=.45, size=int(r.integers(1, 3))))
            puff_layer(c, [(16, 30, 9), (16, 16, 7)], "S", seed=230)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size)
                p.step()
    return fr


# ================================================================== BUFFS / DEBUFFS
def stat_fx(icon, up=True, seed=0):
    fr = frames_of(SW, SH, 14)
    arrows = [(8, 0), (24, 2), (16, 4), (11, 6), (21, 7)]
    for f, c in enumerate(fr):
        if f < 5:
            c.put(c.ring(16, SG, 6 + f * 2.5, 2.4, .35), "M", thr=0.3, lo=f // 2, hi=5)
        for (x, t0) in arrows:
            t = f - t0
            if 0 <= t < 7:
                k = t / 6
                y = (SG - 4 - k * 30) if up else (8 + k * 30)
                c.icon("arrow_up" if up else "arrow_down", x, y, dim=int(k * 3))
        t = f - 3
        if 0 <= t < 10:
            y = 6 - (2 if t == 0 else 0)
            c.icon(icon, 16, y + 2, dim=max(0, t - 7))
            if t == 0:
                c.put(c.disc(16, y + 2, 7), "M", thr=0.3, lo=0, hi=1, under=True)
    return fr


for _n, _ko, _icon, _up, _v, _d in [
    ("atk_up", "공격력 증가", "sword", True, ["blood", "fire", "gold"], "칼 아이콘 + 올라가는 화살표."),
    ("def_up", "방어력 증가", "shield", True, ["steel", "gold", "earth"], "방패 아이콘 + 올라가는 화살표."),
    ("spd_up", "속도 증가", "boot", True, ["wind", "electric", "gold"], "신발 아이콘 + 올라가는 화살표."),
    ("atk_down", "공격력 감소", "sword", False, ["smoke", "dark", "blood"], "칼 아이콘 + 내려가는 화살표."),
    ("def_down", "방어력 감소", "shield", False, ["smoke", "dark", "poison"], "방패 아이콘 + 내려가는 화살표."),
    ("spd_down", "속도 감소", "boot", False, ["smoke", "ice", "mana"], "신발 아이콘 + 내려가는 화살표."),
]:
    def _mk(icon=_icon, up=_up):
        return lambda: stat_fx(icon, up)
    effect(_n, "buff", (SW, SH), 16, _ko, _d + " 버프·디버프를 걸 때 한 번.", _v, pivot=(16, SG), hit=2, anchor="feet")(_mk())


@effect("power_up", "buff", (40, 56), 14, "기 모으기", "몸 둘레로 기운이 거세게 솟구침 (반복). 강화·각성 상태.", ["gold", "fire", "electric", "dark"],
        pivot=(20, 52), hit=-1, anchor="feet", loop=True)
def power_up():
    nz = Noise(240, 32, 8)
    fr = frames_of(40, 56, 8)
    for f, c in enumerate(fr):
        flames = flame_field(c, 4, 36, 52, 46, f, 8, nz)
        hollow = np.clip(1 - np.abs(c.X - 20) / 9, 0, 1)
        c.put(np.clip(flames - hollow * .55, 0, 1), "M", thr=0.25, lo=1, hi=5)
        for i in range(6):
            ph = (f / 8 + i / 6) % 1
            x = 6 + i * 5.6
            c.line(x, 52 - ph * 46, x, 52 - ph * 46 + 4, "M", int(ph * 3), 3)
        c.put(c.ring(20, 52, 16, 2.6, .3), "M", thr=0.3, lo=1, hi=4)
    return fr


@effect("shield_bubble", "buff", (40, 48), 10, "보호막", "몸을 감싸는 반투명 보호막 (반복). 깨질 땐 barrier_break.", ["mana", "holy", "nature", "arcane"],
        pivot=(20, 44), hit=-1, anchor="feet", loop=True)
def shield_bubble():
    fr = frames_of(40, 48, 8)
    for f, c in enumerate(fr):
        d = np.hypot((c.X - 20) / 17, (c.Y - 26) / 19)
        rim = np.clip(1 - np.abs(d - .94) / .08, 0, 1)
        hexes = (np.sin(c.X * .8) * np.sin(c.Y * .8 + c.X * .4) > .82) & (d < .92)
        c.put(rim, "M", thr=0.3, lo=1, hi=3)
        c.code[hexes] = 1 + 4
        y = 8 + (f / 8) * 36
        band = (np.abs(c.Y - y) < 1) & (d < .94)
        c.code[band] = 1 + 2
        c.line(9, 18, 12, 13, "M", 0, 0)
    return fr


@effect("barrier_break", "buff", (48, 48), 20, "보호막 깨짐", "보호막이 유리처럼 깨져 흩어짐.", ["mana", "holy", "nature", "arcane"], hit=0)
def barrier_break():
    r = rng(242)
    shards = [Particle(24 + math.cos(a) * 17, 24 + math.sin(a) * 19, math.cos(a) * s, math.sin(a) * s - .5, int(r.integers(5, 9)), g=.25, drag=.93)
              for a, s in [(r.uniform(0, TAU), r.uniform(1, 2.6)) for _ in range(16)]]
    fr = frames_of(48, 48, 10)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.ring(24, 26, 18, 2.2, 1.1), "M", thr=0.2, lo=0, hi=1)
            for a in range(6):
                ang = TAU * a / 6
                c.line(24, 26, 24 + math.cos(ang) * 17, 26 + math.sin(ang) * 19, "M", 0, 1)
        if f == 1:
            c.put(c.disc(24, 26, 8), "M", thr=0.1, lo=0, hi=2)
        for p in shards:
            if p.alive:
                c.line(p.x, p.y, p.x + 2, p.y - 1, "M", 1 + int(p.k * 3), 2 + int(p.k * 3))
                p.step()
    return fr


@effect("buff_glow", "buff", (32, 48), 16, "강화 빛", "몸에 빛이 한 번 훑고 반짝. 범용 버프 걸기.", ["holy", "gold", "arcane", "heal"],
        pivot=(16, SG), hit=2, anchor="feet")
def buff_glow():
    fr = frames_of(32, 48, 12)
    for f, c in enumerate(fr):
        y = SG - f * 4.5
        if f < 10:
            c.put(c.ring(16, y, 11, 2.6, .3), "M", thr=0.25, lo=0, hi=3)
        for (x, yy, t0) in ((8, 30, 3), (24, 22, 5), (12, 12, 7), (22, 36, 4)):
            t = f - t0
            if 0 <= t < 3:
                c.sparkle(x, yy, [2, 3, 1][t], "M", t)
    return fr


@effect("invincible", "buff", (40, 48), 14, "무적", "반짝이가 몸을 돌고 빛이 깜빡 (반복). 무적 시간.", ["holy", "gold", "pink", "arcane"],
        pivot=(20, 44), hit=-1, anchor="feet", loop=True)
def invincible():
    fr = frames_of(40, 48, 8)
    for f, c in enumerate(fr):
        for i in range(4):
            a = TAU * (f / 8 + i / 4)
            y = 26 + math.sin(a * 2) * 10
            x = 20 + math.cos(a) * 15
            front = math.sin(a) > 0
            c.sparkle(x, y, 2 if front else 1, "M", 0 if front else 2)
        if f % 4 < 2:
            c.put(c.ring(20, 26, 16, 1.2, 1.25), "M", thr=0.4, lo=1, hi=3)
    return fr


@effect("cleanse", "buff", (32, 48), 16, "정화", "검은 기운이 빠져나가고 흰 반짝이가 올라옴. 디버프 해제.", ["holy", "heal", "water"],
        pivot=(16, SG), hit=3, anchor="feet")
def cleanse():
    r = rng(246)
    dark = [(r.uniform(6, 26), r.uniform(14, 40), r.uniform(0, TAU)) for _ in range(8)]
    fr = frames_of(32, 48, 13)
    for f, c in enumerate(fr):
        if f < 6:
            k = f / 5
            bl = [(x + math.cos(a) * k * 10, y + math.sin(a) * k * 6 - k * 6, 2.2 * (1 - k * .6)) for x, y, a in dark]
            puff_layer(c, bl, "S", dissolve=k * .7, seed=246, lo=2)
        if f >= 3:
            for i in range(6):
                ph = ((f - 3) / 9 + i / 6) % 1
                shape(c, "plus" if i % 2 else "star", 6 + i * 4, SG - 2 - ph * 38, ph, "M", 0)
        if f == 3:
            c.put(c.disc(16, 28, 10, 1.5), "M", thr=0.15, lo=0, hi=2)
    return fr


# ================================================================== HEAL
@effect("heal", "heal", (32, 48), 14, "회복", "+ 표시가 몸에서 떠오르고 발밑 링. 기본 회복.", ["heal", "holy", "mana", "pink"],
        pivot=(16, SG), hit=2, anchor="feet")
def heal():
    fr = frames_of(32, 48, 14)
    pl = [(9, 0), (23, 1), (16, 3), (12, 5), (21, 6)]
    for f, c in enumerate(fr):
        if f < 6:
            c.put(c.ring(16, SG, 5 + f * 2.2, 2.4, .35), "M", thr=0.3, lo=f // 2, hi=5)
        if 1 <= f <= 4:
            c.put(c.disc(16, 28, 9 - f, 1.6), "M", thr=0.35, lo=2, hi=4, under=True)
        for (x, t0) in pl:
            t = f - t0
            if 0 <= t < 8:
                k = t / 7
                c.icon("plus" if t0 % 3 == 0 else "plus_s", x, SG - 6 - k * 30, dim=int(k * 3))
        for j in range(4):
            ph = (f / 14 + j / 4) % 1
            if f < 11:
                c.dot(6 + j * 7, SG - ph * 36, "M", 1 + int(ph * 3))
    return fr


@effect("heal_big", "heal", (40, 80), 16, "대회복", "초록 빛기둥이 내려와 감싸고 + 가 쏟아짐.", ["heal", "holy", "mana"], pivot=(20, 76), hit=3, anchor="feet")
def heal_big():
    fr = pillar(40, 80, 14, ground=76, width=10, height=74, rise=2, hold=7, wobble=0, taper=0, particles=0, rings=2, top="flat",
                seed=252, flicker=False)
    for f, c in enumerate(fr):
        for i, (x, t0) in enumerate(((8, 1), (32, 2), (14, 4), (27, 5), (20, 7))):
            t = f - t0
            if 0 <= t < 7:
                c.icon("plus", x, 70 - t * 9, dim=max(0, t - 4))
    return fr


@effect("heal_aoe", "heal", (96, 48), 14, "광역 회복", "넓은 바닥 원에서 + 가 여기저기 솟음. 아군 전체 회복.", ["heal", "holy", "mana"],
        pivot=(48, 32), hit=2, anchor="area")
def heal_aoe():
    r = rng(253)
    pls = [(48 + r.uniform(-38, 38), 32 + r.uniform(-8, 8), int(r.integers(1, 7))) for _ in range(12)]
    fr = frames_of(96, 48, 14)
    for f, c in enumerate(fr):
        k = ease_out((f + 1) / 4)
        if f < 12:
            c.put(c.ring(48, 32, 44 * k, 2.6, .34), "M", thr=0.3, lo=0 if f < 3 else min(4, f // 3), hi=5)
            c.put(c.disc(48, 32, 44 * k, .34) * .45, "M", thr=0.3, lo=3, hi=5, under=True, dither=.1)
        for (x, y, t0) in pls:
            t = f - t0
            if 0 <= t < 7:
                c.icon("plus", x, y - t * 4, dim=max(0, t - 4))
    return fr


@effect("mana_restore", "heal", (32, 48), 14, "마나 회복", "파란 빛 알갱이가 나선으로 몸에 빨려듦.", ["mana", "arcane", "heal"], pivot=(16, SG), hit=6, anchor="feet")
def mana_restore():
    fr = frames_of(32, 48, 14)
    for f, c in enumerate(fr):
        for i in range(10):
            ph = f / 10 - i * .06
            if 0 <= ph <= 1:
                a = TAU * (i / 10 + ph * 1.2)
                rr = 14 * (1 - ph)
                y = 8 + ph * 20 + i * 1.2
                c.sparkle(16 + math.cos(a) * rr, y + math.sin(a) * rr * .3, 1 if ph < .8 else 0, "M", 1 if ph < .5 else 0)
        if 7 <= f <= 10:
            c.put(c.disc(16, 28, 9 - (f - 7) * 2, 1.5), "M", thr=0.2, lo=0, hi=3)
            c.put(c.ring(16, SG, 6 + (f - 7) * 3, 2.4, .35), "M", thr=0.3, lo=1, hi=5)
    return fr


@effect("revive", "heal", (48, 80), 14, "부활", "하늘에서 빛이 내려오고 깃털이 흩날리며 일어남.", ["holy", "heal", "pink"], pivot=(24, 76), hit=6, anchor="feet")
def revive():
    fr = pillar(48, 80, 16, ground=76, width=8, height=76, rise=3, hold=8, wobble=0, taper=-.25, particles=8, p_kind="plus",
                p_dir=1, top="flat", seed=255, flicker=False, rings=0)
    r = rng(255)
    fs = [(r.uniform(6, 42), r.uniform(0, TAU), r.uniform(0, 4)) for _ in range(6)]
    for f, c in enumerate(fr):
        for (x, w, d) in fs:
            t = f - d - 4
            if t >= 0:
                y = 20 + t * 4
                if y < 74:
                    c.icon("feather", x + math.sin(w + t * .6) * 4, y, dim=min(3, max(0, int(t) - 8)), flip=math.cos(w + t * .6) > 0)
        if f == 6:
            c.put(c.disc(24, 56, 14, 1.4), "M", thr=0.1, lo=0, hi=2)
            c.put(c.star(24, 56, 22, 22, 2.0), "M", thr=0.15, lo=0, hi=2)
    return fr


@effect("regen", "heal", (32, 48), 8, "재생 (지속)", "작은 + 가 천천히 피어오름 (반복). 지속 회복 상태.", ["heal", "holy", "mana"], pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def regen():
    return aura_loop(SW, SH, 12, ground=SG, body_w=9, height=34, kind="plus_s", count=5, base=True, seed=257, sway=1)


@effect("heal_tick", "heal", (32, 32), 16, "회복 틱", "지속 회복 틱마다: + 가 퐁.", ["heal", "holy", "mana"], hit=0)
def heal_tick():
    return tick_pop(32, 32, 9, 16, 20, kind="plus", count=5, sp=(.8, 1.6), g=-.05, flash_r=4, seed=258, icon="plus")
