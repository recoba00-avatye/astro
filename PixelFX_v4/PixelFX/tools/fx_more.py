"""v4: fill dot / cc / buff / heal / aoe / projectile / arrow / cast / move / death up to 20 each."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import (TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs, pillar, spikes, nova, rain, aura_loop,
                     tick_pop, cloud_loop, vortex_loop, magic_circle, orbit_loop, bob_loop, projectile, dash_dust)
from fx_elements import flame_field, bolt_points, draw_bolt, tornado
from kit import (sweep, thrust, dome_loop, beam, cone, cage, wall, orb_loop, paste, stamp, dim, radial_lines, poly, rot_pts,
                 shaded, spinner, sched, ease_in, rrect_ring)

SW, SH, SG = 32, 48, 44


# ================================================================== DOT (+6)
@effect("rot_status", "dot", (SW, SH), 10, "부패 (지속)", "몸에서 썩은 기운이 보글보글 + 파리가 맴돎 (반복).", ["poison", "earth", "dark"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def rot_status():
    fr = aura_loop(SW, SH, 8, ground=SG, body_w=8, height=30, kind="bubble", count=7, base=False, seed=1101, speed=.6)
    for f, c in enumerate(fr):
        for i in range(2):
            a = TAU * (f / 8 * (2 if i else -3)) + i * 2
            c.dot(16 + math.cos(a) * 9, 10 + math.sin(a * 1.7) * 4 + i * 3, "M", 5)
        c.put(c.disc(16, SG - 1, 9, .3) * .7, "M", thr=0.3, lo=3, hi=4, under=True)
    return fr


@effect("rot_tick", "dot", (32, 32), 16, "부패 피해", "부패 틱: 썩은 거품이 퍽 터짐.", ["poison", "earth", "dark"], hit=0)
def rot_tick():
    return tick_pop(32, 32, 9, 16, 16, kind="bubble", count=6, sp=(1.0, 1.8), g=.08, flash_r=4, seed=1102)


@effect("manaburn_status", "dot", (SW, SH), 12, "마나 연소 (지속)", "몸에서 푸른 불꽃이 타오르며 마나가 빠져나감 (반복).", ["mana", "arcane", "electric"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def manaburn_status():
    nz = Noise(1103, 32, 8)
    fr = aura_loop(SW, SH, 8, ground=SG, body_w=8, height=36, kind="star", count=6, base=False, seed=1103)
    for f, c in enumerate(fr):
        for (x, base, h) in ((11, 42, 9), (21, 41, 10), (16, 32, 7)):
            c.put(flame_field(c, x - 3, x + 3, base, h, f, 8, nz), "M", thr=0.3, lo=0, hi=4)
    return fr


@effect("manaburn_tick", "dot", (32, 32), 18, "마나 연소 피해", "마나 연소 틱: 푸른 별 조각이 튐.", ["mana", "arcane", "electric"], hit=0)
def manaburn_tick():
    return tick_pop(32, 32, 8, 16, 16, kind="star", count=6, sp=(1.4, 2.4), g=.05, flash_r=4, seed=1104)


@effect("doom_status", "dot", (32, 32), 8, "파멸 표식 (지속)", "머리 위 해골을 둘러싼 고리가 한 칸씩 꺼짐 (반복). 시간이 다하면 doom_tick.", ["dark", "blood", "smoke"],
        pivot=(16, 26), hit=-1, anchor="head", loop=True)
def doom_status():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        for i in range(8):
            a = TAU * i / 8 - math.pi / 2
            on = i != f
            c.put(c.disc(16 + math.cos(a) * 11, 14 + math.sin(a) * 11, 1.8), "M", thr=0.1, lo=1 if on else 4, hi=3 if on else 5)
        c.icon("skull", 16, 14 + (1 if f % 4 == 0 else 0))
    return fr


@effect("doom_tick", "dot", (48, 48), 16, "파멸 폭발", "파멸 표식이 끝날 때: 해골이 번쩍이며 검은 폭발.", ["dark", "blood", "smoke"], hit=1, tags=["shake"])
def doom_tick():
    fr = burst(48, 48, 12, flash=6, star=20, ring=(8, 22), sparks=10, shape_kind="spiky", spiky_n=12, smoke=5, seed=1106)
    for f, c in enumerate(fr):
        if f < 4:
            c.icon("skull", 24, 24, scale=2, dim=f // 2)
    return fr


# ================================================================== CC (+10)
@effect("knockback", "cc", (64, 32), 20, "넉백", "맞은 자리에서 오른쪽으로 밀려나는 속도선 + 먼지. 왼쪽으로 밀 땐 flip.", ["steel", "wind", "smoke"],
        pivot=(20, 16), hit=0, anchor="center")
def knockback():
    r = rng(1201)
    fr = frames_of(64, 32, 10)
    ls = [(r.uniform(-10, 10), r.uniform(10, 22), r.uniform(0, 3)) for _ in range(7)]
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.star(20, 16, 10 - f * 3, 7, 1.3), "M", thr=0.15, lo=0, hi=2)
        for (dy, ln, d) in ls:
            t = f - d
            if 0 <= t < 7:
                x = 20 + t * 6
                c.line(x - ln * (1 - t / 8), 16 + dy, x, 16 + dy, "M", min(5, 3 + t // 3), min(5, 1 + t // 2))
        if 2 <= f <= 8:
            puff_layer(c, [(14 + (f - 2) * 3, 27, 2 + (f - 2) * .5)], "S", dissolve=max(0, (f - 5) / 3), seed=f)
    return fr


@effect("knockup", "cc", (32, 64), 20, "에어본", "바닥에서 위로 솟구치는 선 + 발밑 먼지 링. 띄우기.", ["steel", "wind", "earth"], pivot=(16, 58), hit=0, anchor="feet")
def knockup():
    r = rng(1202)
    fr = frames_of(32, 64, 10)
    ls = [(r.uniform(-10, 10), r.uniform(10, 18), r.uniform(0, 3)) for _ in range(8)]
    for f, c in enumerate(fr):
        for (dx, ln, d) in ls:
            t = f - d
            if 0 <= t < 7:
                y = 56 - t * 7
                c.line(16 + dx, y + ln * (1 - t / 8), 16 + dx, y, "M", min(5, 3 + t // 3), min(5, 1 + t // 2))
        if f < 6:
            c.put(c.ring(16, 58, 5 + f * 2.2, 1.3, .32), "M", thr=0.3, lo=1 + f // 2, hi=5)
        if 1 <= f <= 7:
            puff_layer(c, [(16 + s * (4 + f * 1.5), 57, 2 + f * .4) for s in (-1, 1)], "S", dissolve=max(0, (f - 4) / 3), seed=f)
    return fr


@effect("pull", "cc", (64, 32), 18, "끌어당김", "갈고리 화살표가 왼쪽으로 줄지어 당겨짐 (대상 → 시전자). 끌어오기.", ["arcane", "dark", "steel", "water"],
        pivot=(8, 16), hit=-1, anchor="center")
def pull():
    fr = frames_of(64, 32, 10)
    for f, c in enumerate(fr):
        for i in range(4):
            x = 60 - ((i * 14 + f * 6) % 56)
            k = (x - 4) / 56
            for s in (-1, 1):
                c.line(x, 16, x + 6, 16 + s * 6, "M", 1 + int((1 - k) * 2), 3 + int((1 - k) * 2))
        c.put(c.disc(6, 16, 3 + .5 * math.sin(f)), "M", thr=0.1, lo=0, hi=3)
    return fr


@effect("trip", "cc", (48, 32), 16, "넘어짐", "발밑에 먼지가 퍽 + 별이 튀어 오름. 넘어뜨리기·발걸기.", ["gold", "earth", "smoke"], pivot=(24, 26), hit=0, anchor="feet")
def trip():
    r = rng(1204)
    st = [Particle(24, 22, math.cos(a) * 1.6, -2.4 + abs(math.cos(a)), 9, g=.3) for a in (-2.5, -1.9, -1.2, -.6)]
    fr = frames_of(48, 32, 12)
    for f, c in enumerate(fr):
        if f < 8:
            puff_layer(c, [(24 + s * (3 + f * 2), 26 - f * .3, 2.5 + f * .5) for s in (-1, -.3, .3, 1)], "S", dissolve=max(0, (f - 4) / 4), seed=f)
        for p in st:
            if p.alive:
                c.icon("star", p.x, p.y, dim=max(0, int(p.k * 4) - 1))
                p.step()
        if f < 2:
            c.put(c.ring(24, 26, 6 + f * 4, 1.2, .35), "M", thr=0.3, lo=1, hi=4)
    return fr


@effect("polymorph", "cc", (48, 48), 16, "변이", "펑! 연기와 물음표 + 반짝이. 동물·물건으로 변신시키기.", ["pink", "arcane", "heal", "smoke"], pivot=(24, 40), hit=3, anchor="feet")
def polymorph():
    fr = puffs(48, 48, 14, cx=24, cy=30, count=8, spread=12, rise=.5, r0=3, r1=8, seed=1205, flash=True, ring=True)
    r = rng(1205)
    for f, c in enumerate(fr):
        if 3 <= f <= 11:
            c.icon("question", 24, 22 - (f - 3) * .8, scale=2, dim=max(0, f - 9))
        if f in (2, 5, 8):
            for _ in range(2):
                c.sparkle(r.uniform(6, 42), r.uniform(6, 36), 2, "A", 0)
    return fr


@effect("paralyze", "cc", (SW, SH), 14, "마비 (지속)", "몸 위를 지그재그 전기가 타닥타닥 (반복). 움직일 수 없음.", ["electric", "gold", "holy"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def paralyze():
    fr = frames_of(SW, SH, 8)
    for f, c in enumerate(fr):
        rr = np.random.default_rng(1206 + f)
        for _ in range(3):
            x0 = rr.uniform(6, 26); y0 = rr.uniform(8, 40)
            pts = bolt_points(x0, y0, x0 + rr.uniform(-10, 10), y0 + rr.uniform(-12, 12), 5, 3, rr)
            draw_bolt(c, pts, core=0, glow=3, thick=True)
        c.put(c.ring(16, SG, 9, 1.1, .35), "M", thr=0.3, lo=1 if f % 2 else 3, hi=4)
        if f % 2 == 0:
            c.sparkle(rr.uniform(6, 26), rr.uniform(6, 40), 1, "M", 0)
    return fr


@effect("time_stop", "cc", (48, 48), 8, "시간 정지 (지속)", "시계 문양이 멈춰 선 채 째깍 떨림, 회색 고리 (반복). 정지·동결.", ["smoke", "mana", "gold", "arcane"],
        pivot=(24, 24), hit=-1, anchor="center", loop=True)
def time_stop():
    fr = frames_of(48, 48, 8)
    for f, c in enumerate(fr):
        c.put(c.ring(24, 24, 19, 1.6), "M", thr=0.25, lo=2, hi=4)
        radial_lines(c, 24, 24, 15, 18, 12, grp="M", i0=1, i1=2)
        a = -math.pi / 2 + (.05 if f % 4 == 0 else 0)
        c.line(24, 24, 24 + math.cos(a) * 12, 24 + math.sin(a) * 12, "M", 1, 0)
        c.line(24, 24, 24 + math.cos(a + 2.1) * 8, 24 + math.sin(a + 2.1) * 8, "M", 2, 1)
        c.dot(23.5, 23.5, "M", 0, 2)
        if f in (0, 4):
            c.put(c.ring(24, 24, 22, .9), "M", thr=0.3, lo=1, hi=3)
    return fr


@effect("disarm", "cc", (32, 32), 16, "무장 해제", "손에서 칼 아이콘이 튕겨 나가 빙글 돌며 떨어짐. 공격 불가.", ["steel", "gold", "blood"], pivot=(16, 16), hit=0)
def disarm():
    fr = frames_of(32, 32, 12)
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.star(14, 18, 8, 8, 1.3), "M", thr=0.15, lo=0, hi=2)
        x = 14 + f * 1.4; y = 18 - 9 * math.sin(min(1, f / 11) * math.pi) + f * .6
        c.icon("sword", x, y, flip=f % 2 == 1, dim=max(0, f - 9))
        if f == 2:
            c.icon("xmark", 8, 8)
    return fr


@effect("chain_bind", "cc", (SW, SH), 10, "사슬 속박 (지속)", "사슬 고리가 몸을 감고 천천히 돎 (반복). 이동 불가.", ["steel", "dark", "gold"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def chain_bind():
    fr = frames_of(SW, SH, 8)
    for f, c in enumerate(fr):
        for yy, ph in ((16, 0), (26, .5), (36, .25)):
            for i in range(12):
                a = TAU * (i / 12 + f / 16 + ph)
                x = 16 + math.cos(a) * 11; y = yy + math.sin(a) * 3
                front = math.sin(a) > 0
                if i % 2 == 0:
                    c.put(c.ring(x, y, 1.4, .7), "M", thr=0.2, lo=1 if front else 3, hi=3 if front else 5)
                else:
                    c.dot(x, y, "M", 2 if front else 4)
    return fr


@effect("banish", "cc", (SW, 64), 14, "추방", "발밑 차원문이 열리고 몸이 빛줄기로 빨려 들어가듯 사라짐.", ["arcane", "dark", "holy"], pivot=(16, 58), hit=6, anchor="feet")
def banish():
    fr = frames_of(SW, 64, 14)
    for f, c in enumerate(fr):
        k = min(1, f / 4) * (1 if f < 11 else (13 - f) / 2)
        c.put(c.disc(16, 58, 13 * k, .32), "M", thr=0.1, lo=3, hi=5)
        c.put(c.ring(16, 58, 13 * k, 1.4, .32), "M", thr=0.25, lo=1, hi=3)
        if 3 <= f <= 10:
            w = max(.5, 6 * (1 - (f - 3) / 8))
            c.put(np.clip(1 - np.abs(c.X - 16) / w, 0, 1) * (c.Y < 58) * (c.Y > 10 + (f - 3) * 5), "M", thr=0.25, lo=0, hi=3)
            for i in range(3):
                y = 58 - ((i * 13 + f * 5) % 44)
                c.dot(16 + math.sin(i + f) * w, y, "M", 1)
    return fr


# ================================================================== BUFF (+8)
@effect("crit_up", "buff", (SW, SH), 16, "치명타 증가", "칼 아이콘이 솟으며 번쩍 + 빨간 십자 섬광.", ["blood", "gold", "fire"], pivot=(16, SG), hit=3, anchor="feet")
def crit_up():
    fr = pillar(SW, SH, 14, ground=SG, width=4, height=40, rise=2, hold=5, particles=6, p_kind="star", seed=1301)
    for f, c in enumerate(fr):
        y = 38 - ease_out(min(1, f / 6)) * 22
        c.icon("sword", 16, y, dim=max(0, f - 11))
        if f == 6:
            c.put(c.star(16, y, 12, 12, 1.5), "M", thr=0.15, lo=0, hi=1)
    return fr


@effect("evasion_up", "buff", (SW, SH), 16, "회피 증가", "옆으로 잔상이 스치고 장화 아이콘 + 바람 줄. 회피율 상승.", ["wind", "steel", "holy"], pivot=(16, SG), hit=3, anchor="feet")
def evasion_up():
    fr = frames_of(SW, SH, 14)
    for f, c in enumerate(fr):
        for i in range(3):
            t = f - i * 2
            if 0 <= t < 8:
                y = 14 + i * 9
                c.line(2 + t * 3, y, 10 + t * 3, y, "M", 1 + t // 3, 4)
        y = 36 - ease_out(min(1, f / 6)) * 18
        c.icon("boot", 16, y, dim=max(0, f - 11))
        if f in (5, 9):
            c.sparkle(24, y - 5, 1, "M", 0)
    return fr


@effect("lifesteal_aura", "buff", (SW, SH), 10, "흡혈 (지속)", "주변에서 붉은 방울이 몸 쪽으로 빨려 듦 (반복). 공격 시 체력 흡수 상태.", ["blood", "dark", "heal"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def lifesteal_aura():
    r = rng(1303)
    pts = [(r.uniform(0, TAU), r.random()) for _ in range(8)]
    fr = frames_of(SW, SH, 8)
    for f, c in enumerate(fr):
        for (a, p0) in pts:
            p = (p0 + f / 8) % 1
            d = 15 * (1 - p) + 2
            c.icon("drop", 16 + math.cos(a) * d, 26 + math.sin(a) * d * 1.3, dim=int(p * 2))
        c.put(c.ring(16, SG, 9, 1.2, .35), "M", thr=0.3, lo=2, hi=4)
    return fr


@effect("reflect_shield", "buff", (48, 48), 10, "반사막 (지속)", "거울 같은 각진 막 + 튕겨 나가는 빛 (반복). 피해 반사.", ["steel", "holy", "arcane"],
        pivot=(24, 44), hit=-1, anchor="feet", loop=True)
def reflect_shield():
    fr = frames_of(48, 48, 8)
    for f, c in enumerate(fr):
        pts = [(24 + math.cos(-math.pi + i * math.pi / 5) * 20, 44 + math.sin(-math.pi + i * math.pi / 5) * 26) for i in range(6)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            hi = (i == f % 5)
            c.line(a[0], a[1], b[0], b[1], "M", 0 if hi else 2, 0 if hi else 3)
            c.line(a[0], a[1] + 1, b[0], b[1] + 1, "M", 3, 4)
            if hi:
                mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                c.sparkle(mx, my, 2, "M", 0)
                c.line(mx, my, mx + (mx - 24) * .4, my + (my - 44) * .3, "M", 1, 3)
        c.put(c.ring(24, 44, 20, 1.2, .3), "M", thr=0.3, lo=2, hi=4)
    return fr


@effect("rage", "buff", (SW, SH), 12, "분노 (지속)", "붉은 들쭉날쭉 기운 + 머리 위 화난 표시가 꿈틀 (반복). 공격력↑ 방어력↓.", ["blood", "fire", "dark"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def rage():
    nz = Noise(1305, 32, 8)
    fr = frames_of(SW, SH, 8)
    for f, c in enumerate(fr):
        c.put(flame_field(c, 3, 29, SG, 30, f, 8, nz) * (np.abs(c.X - 16) > 6), "M", thr=0.35, lo=1, hi=5)
        c.icon("anger", 22 + (f % 2), 7 - (f % 4 == 0))
    return fr


@effect("stealth", "buff", (SW, SH), 16, "은신", "몸이 지글지글 일그러지며 연기 속으로 사라짐. 투명화 시작.", ["smoke", "dark", "arcane"], pivot=(16, SG), hit=6, anchor="feet")
def stealth():
    fr = frames_of(SW, SH, 12)
    for f, c in enumerate(fr):
        k = f / 11
        for yy in range(6, SG):
            if (yy + f) % 4 == 0 and (yy // 4 + f) % 3:
                off = math.sin(yy * .7 + f) * 3 * k
                c.line(8 + off, yy, 24 + off, yy, "M", 3 + int(k * 2), 4 + int(k))
        puff_layer(c, [(16 + s * (4 + k * 6), SG - 4 - k * 8 - abs(s) * 6, 3 + k * 3) for s in (-1, 0, 1)], "S", dissolve=max(0, k - .5) * 2, seed=f)
    return fr


@effect("vulnerable", "buff", (32, 24), 8, "취약 (지속)", "머리 위 금 간 방패가 흔들림 (반복). 받는 피해 증가 디버프.", ["blood", "smoke", "steel"], pivot=(16, 20), hit=-1, anchor="head", loop=True)
def vulnerable():
    fr = frames_of(32, 24, 8)
    for f, c in enumerate(fr):
        x = 16 + round(math.sin(TAU * f / 8))
        c.icon("shield", x, 11)
        c.line(x - 1, 7, x + 1, 10, "M", 5, 5); c.line(x + 1, 10, x - 1, 13, "M", 5, 5)
        c.icon("arrow_down", x + 9, 12 + (f % 4 == 0))
    return fr


@effect("haste_aura", "buff", (SW, SH), 14, "가속 (지속)", "몸 뒤로 흐르는 속도선 + 발밑 시계 링 (반복). 이동·공격 속도↑.", ["gold", "wind", "electric"],
        pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def haste_aura():
    fr = frames_of(SW, SH, 8)
    for f, c in enumerate(fr):
        for i in range(5):
            y = 10 + i * 7
            x = 30 - ((i * 7 + f * 5) % 30)
            c.line(x, y, x + 6, y, "M", 2, 4)
        c.put(c.ring(16, SG, 10, 1.2, .35), "M", thr=0.3, lo=1, hi=3)
        a = TAU * f / 8
        c.dot(16 + math.cos(a) * 10, SG + math.sin(a) * 3.5, "M", 0, 2)
    return fr


# ================================================================== HEAL (+13)
@effect("heal_rain", "heal", (64, 64), 16, "치유의 비", "범위에 초록 빗방울과 + 가 내려 회복.", ["heal", "holy", "mana"], pivot=(32, 54), hit=4, anchor="area")
def heal_rain():
    fr = rain(64, 64, 16, ground=54, count=14, kind="drop", angle=.1, fall=26, fall_frames=3, impact="splash", seed=1401, spread=52)
    r = rng(1401)
    for f, c in enumerate(fr):
        for _ in range(3):
            if f < 13:
                c.icon("plus_s", r.uniform(8, 56), r.uniform(16, 52), dim=f // 6)
    return fr


@effect("heal_wave", "heal", (64, 32), 16, "치유 파동", "발밑에서 초록 고리가 퍼지며 + 가 피어오름. 주변 아군 회복.", ["heal", "holy", "mana"], pivot=(32, 24), hit=1, anchor="feet")
def heal_wave():
    return nova(64, 32, 11, cx=32, cy=24, r_max=30, sy=.36, th=2.4, p_kind="plus_s", particles=16, seed=1402)


@effect("heal_circle", "heal", (64, 48), 12, "치유 마법진", "발밑 마법진이 돌며 + 가 솟아오름.", ["heal", "holy", "mana", "nature"], pivot=(32, 38), hit=5, anchor="feet")
def heal_circle():
    fr = magic_circle(64, 48, 14, cx=32, cy=38, r=24, sides=4, runes=6, seed=1403)
    au = aura_loop(64, 48, 14, cx=32, ground=38, body_w=14, height=32, kind="plus_s", count=10, base=False, seed=1403)
    for f, c in enumerate(fr):
        if 3 <= f <= 12:
            paste(c, au[f], 0, 0)
    return fr


@effect("heal_beam", "heal", (128, 24), 16, "치유 광선", "시전자에서 아군까지 이어지는 초록 빛줄기 (기준점 = 시전자).", ["heal", "holy", "mana"], pivot=(2, 12), hit=2)
def heal_beam():
    fr = beam(128, 24, 12, y=12, x0=2, w=2.6, kind="holy", seed=1404, end_burst=False)
    for f, c in enumerate(fr):
        for i in range(4):
            x = 10 + ((i * 31 + f * 9) % 110)
            c.icon("plus_s", x, 12 + math.sin(i + f) * 4)
    return fr


@effect("potion_drink", "heal", (SW, SH), 14, "물약 마심", "몸에서 거품이 보글보글 솟고 하트가 퐁. 물약 사용.", ["blood", "heal", "mana", "pink"], pivot=(16, SG), hit=4, anchor="feet")
def potion_drink():
    fr = aura_loop(SW, SH, 12, ground=SG, body_w=8, height=34, kind="bubble", count=10, base=True, seed=1405)
    for f, c in enumerate(fr):
        if 4 <= f <= 11:
            c.icon("heart", 16, 14 - (f - 4) * 1.2, dim=max(0, f - 9), scale=2 if f == 4 else 1)
    return fr


@effect("nature_heal", "heal", (SW, SH), 12, "자연 치유", "발밑에서 꽃이 피고 잎이 감싸 오르며 회복.", ["nature", "heal", "pink"], pivot=(16, SG), hit=4, anchor="feet")
def nature_heal():
    fr = aura_loop(SW, SH, 12, ground=SG, body_w=9, height=34, kind="leaf", count=9, base=False, seed=1406)
    for f, c in enumerate(fr):
        for i, x in enumerate((7, 16, 25)):
            t = f - i
            if t >= 1:
                c.icon("flower", x, SG - 2 - min(3, t), dim=max(0, f - 10))
    return fr


@effect("holy_light", "heal", (SW, 80), 14, "성스러운 빛", "하늘에서 내려온 빛줄기가 감싸고 깃털이 흩날림. 큰 회복.", ["holy", "heal", "gold"], pivot=(16, 74), hit=3, anchor="feet")
def holy_light():
    fr = frames_of(SW, 80, 14)
    r = rng(1407)
    fe = [(r.uniform(4, 28), r.uniform(10, 60), r.random()) for _ in range(6)]
    for f, c in enumerate(fr):
        k = min(1, f / 3) * (1 if f < 10 else (14 - f) / 4)
        top = 74 - 74 * min(1, (f + 1) / 3)
        h = np.clip(1 - np.abs(c.X - 16) / (8 * k + .5), 0, 1) * (c.Y >= top) * (c.Y < 75)
        c.put(h * (0.7 + .3 * np.sin(c.Y * .3 - f)), "M", thr=0.15, lo=0, hi=4, dither=.1)
        c.put(c.ring(16, 74, 11 * k, 1.3, .32), "M", thr=0.3, lo=1, hi=3)
        for (x, y, ph) in fe:
            if f >= 3:
                c.icon("feather", x + math.sin(f * .6 + ph * 6) * 2, y + f * 1.2, dim=max(0, f - 11))
    return fr


@effect("mana_regen", "heal", (SW, SH), 8, "마나 재생 (지속)", "푸른 구슬이 천천히 몸으로 스며듦 (반복).", ["mana", "arcane", "water"], pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def mana_regen():
    fr = aura_loop(SW, SH, 12, ground=SG, body_w=10, height=34, kind="dot2", count=10, base=True, seed=1408, rise=False, speed=.5, glow=0)
    for f, c in enumerate(fr):
        c.icon("orb", 16, 8 + (f % 12) * 2.5, dim=(f % 12) // 5)
    return fr


@effect("heal_burst", "heal", (64, 64), 16, "대회복 폭발", "커다란 + 가 번쩍이며 빛살과 작은 + 가 사방으로. 회복 크리티컬.", ["heal", "holy", "mana", "pink"], pivot=(32, 32), hit=1)
def heal_burst():
    fr = burst(64, 64, 12, flash=8, star=0, ring=(10, 28), sparks=12, spark_kind="plus", sparkles=6, seed=1409)
    for f, c in enumerate(fr):
        if f < 7:
            s = 3 if f < 2 else 2
            c.icon("plus", 32, 32 - f * .5, scale=s, dim=max(0, f - 4))
        if f in (1, 2):
            radial_lines(c, 32, 32, 14 + f * 3, 22 + f * 5, 12, grp="M", i0=1, i1=3)
    return fr


@effect("heal_bubble", "heal", (48, 48), 10, "치유 거품 (지속)", "몸을 감싼 둥근 거품 속에서 + 가 떠오름 (반복). 지속 회복 보호막.", ["heal", "water", "pink"], pivot=(24, 44), hit=-1, anchor="feet", loop=True)
def heal_bubble():
    fr = dome_loop(48, 48, 8, cx=24, gy=44, r=19, kind="plus", hexes=False, seed=1410, sy=1.0)
    for f, c in enumerate(fr):
        c.icon("plus_s", 24 + round(math.sin(f) * 3), 34 - (f * 2.5) % 20)
    return fr


@effect("drain_heal", "heal", (64, 32), 16, "흡수 회복", "오른쪽(대상)에서 빛 구슬이 곡선을 그리며 왼쪽(시전자)으로 흘러옴. 흡혈·흡수.", ["blood", "heal", "dark", "mana"],
        pivot=(4, 16), hit=-1, anchor="center")
def drain_heal():
    r = rng(1411)
    os_ = [(r.uniform(-1, 1), r.uniform(0, 8)) for _ in range(9)]
    fr = frames_of(64, 32, 14)
    for f, c in enumerate(fr):
        for (bend, d) in os_:
            t = (f - d) / 7
            if 0 <= t <= 1:
                x = 60 - 56 * t
                y = 16 + bend * 10 * math.sin(t * math.pi)
                c.put(c.disc(x, y, 1.8), "M", thr=0.1, lo=0, hi=3)
                c.dot(x + 2, y - bend * .5, "M", 4)
        if f >= 6:
            c.put(c.ring(4, 16, 3 + (f % 3), 1.0), "M", thr=0.3, lo=1, hi=4)
    return fr


@effect("heal_totem", "heal", (SW, SH), 8, "치유 토템 (지속)", "바닥에 세운 빛 기둥이 맥동하며 + 를 뿜음 (반복). 설치형 회복.", ["heal", "nature", "holy"], pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def heal_totem():
    fr = frames_of(SW, SH, 8)
    for f, c in enumerate(fr):
        p = .5 + .5 * math.sin(TAU * f / 8)
        pts = [(12, SG), (13, 14), (16, 10), (19, 14), (20, SG)]
        shaded(c, poly(c, pts), lo=1, hi=5)
        c.put(c.disc(16, 12, 3 + p * 1.5), "M", thr=0.1, lo=0, hi=2)
        c.put(c.ring(16, SG, 9 + p * 3, 1.0, .35), "M", thr=0.3, lo=2, hi=4)
        for i in range(2):
            t = (f / 8 + i * .5) % 1
            c.icon("plus_s", 16 + (8 if i else -8) * t, 12 - t * 10, dim=int(t * 3))
    return fr


@effect("group_heal", "heal", (96, 48), 14, "단체 회복", "범위 곳곳에 작은 빛기둥이 차례로 솟고 + 가 반짝.", ["heal", "holy", "mana"], pivot=(48, 42), hit=4, anchor="area")
def group_heal():
    fr = frames_of(96, 48, 14)
    cols = [(14, 0), (34, 2), (54, 1), (74, 3), (88, 2), (24, 4), (64, 5)]
    sub = pillar(16, 48, 10, ground=42, width=3, height=34, rise=2, hold=3, particles=4, p_kind="plus", seed=1413)
    for f, c in enumerate(fr):
        for (x, d) in cols:
            stamp(c, sub, x, 42, f - d, (8, 42))
        c.put(c.ring(48, 42, 44, 1.2, .2), "M", thr=0.3, lo=2, hi=4)
    return fr


# ================================================================== AOE (+6)
@effect("giant_meteor", "aoe", (96, 96), 16, "거대 운석", "하늘에서 큰 운석이 비스듬히 떨어져 거대한 폭발.", ["fire", "dark", "ice", "arcane"], pivot=(48, 70), hit=6, anchor="area", tags=["shake"])
def giant_meteor():
    from fx_attack import _explosion
    ex = _explosion(96, 96, 14, 1.6, 1501)
    fr = frames_of(96, 96, 20)
    for f, c in enumerate(fr):
        if f < 6:
            k = f / 6
            hx, hy = 10 + (48 - 10) * k, -6 + (68 + 6) * k
            h = c.disc(hx, hy, 9)
            tail, _ = c.seg(hx, hy, hx - 22, hy - 40, 9, 1)
            c.put(np.maximum(h, tail * .85), "M", thr=0.12, gamma=.8)
            c.put(c.disc(hx + 1, hy + 2, 5), "M", thr=0.05, lo=0, hi=1)
            c.put(c.ring(48, 70, 30, 1.2, .3), "M", thr=0.3, lo=2 + (f % 2), hi=4)
        else:
            paste(c, ex[min(13, f - 6)], 0, 4)
            if f - 6 < 5:
                c.put(c.ring(48, 72, 12 + (f - 6) * 9, 2, .35), "M", thr=0.3, lo=f - 6, hi=5)
    return fr


@effect("fissure", "aoe", (128, 48), 18, "균열", "땅이 오른쪽으로 쩍쩍 갈라지며 바위 가시가 솟음 (기준점 = 시작점).", ["earth", "rock", "fire"], pivot=(4, 40), hit=4, anchor="feet", tags=["shake"])
def fissure():
    r = rng(1502)
    pts = [(4, 40)]
    for i in range(1, 13):
        pts.append((4 + i * 10, 40 + r.uniform(-2, 2)))
    items = [(x, r.uniform(10, 18), r.uniform(3, 5), i * .7, r.uniform(-.2, .2)) for i, (x, y) in enumerate(pts[1::2])]
    sp = spikes(128, 48, 16, ground=41, items=items, style="rock", seed=1502, grow=2, hold=8)
    fr = frames_of(128, 48, 16)
    for f, c in enumerate(fr):
        n = min(len(pts) - 1, f * 2)
        for a, b in zip(pts[:n + 1], pts[1:n + 1]):
            c.line(a[0], a[1], b[0], b[1], "M", 5, 5)
            c.line(a[0], a[1] - 1, b[0], b[1] - 1, "M", 2, 3)
        paste(c, sp[f], 0, 0)
    return fr


@effect("acid_rain", "aoe", (96, 64), 18, "산성비", "범위에 독 빗방울이 쏟아지고 바닥에서 지글지글 거품.", ["poison", "nature", "dark"], pivot=(48, 54), hit=3, anchor="area")
def acid_rain():
    fr = rain(96, 64, 18, ground=54, count=32, kind="drop", angle=.15, fall=30, fall_frames=3, impact="splash", seed=1503, spread=84, item_size=1.2)
    r = rng(1503)
    bb = [(r.uniform(10, 86), r.uniform(50, 58), r.uniform(0, 18)) for _ in range(12)]
    for f, c in enumerate(fr):
        for (x, y, t0) in bb:
            if 0 <= f - t0 < 4:
                shape(c, "bubble", x, y - (f - t0), (f - t0) / 4, "M", 1)
    return fr


@effect("ring_blast", "aoe", (96, 64), 18, "고리 폭발", "범위 가장자리를 따라 폭발이 빙 둘러 차례로 터짐.", ["fire", "arcane", "electric", "holy"], pivot=(48, 40), hit=4, anchor="area", tags=["shake"])
def ring_blast():
    from fx_attack import _explosion
    ex = _explosion(32, 32, 10, .5, 1504)
    fr = frames_of(96, 64, 18)
    for f, c in enumerate(fr):
        c.put(c.ring(48, 40, 36, 1.1, .38), "M", thr=0.3, lo=1 if f < 3 else 3, hi=4)
        for i in range(8):
            a = TAU * i / 8
            stamp(c, ex, 48 + math.cos(a) * 36, 40 + math.sin(a) * 36 * .38, f - i, (16, 19))
    return fr


@effect("consecrate", "aoe", (96, 40), 12, "축성", "바닥에 빛의 원이 새겨지고 빛 기둥이 일렁이며 솟음. 성스러운 땅.", ["holy", "gold", "heal"], pivot=(48, 28), hit=3, anchor="area")
def consecrate():
    fr = magic_circle(96, 40, 16, cx=48, cy=28, r=42, sy=.3, sides=8, runes=10, seed=1505)
    au = aura_loop(96, 40, 16, cx=48, ground=28, body_w=36, height=26, kind="plus", count=18, base=False, seed=1505)
    for f, c in enumerate(fr):
        if 4 <= f <= 14:
            paste(c, au[f], 0, 0)
    return fr


@effect("gravity_well", "aoe", (96, 64), 14, "중력장", "범위 가운데로 돌 부스러기와 빛이 빨려 들며 소용돌이. 끌어모으기.", ["arcane", "dark", "mana"], pivot=(48, 40), hit=-1, anchor="area", loop=True)
def gravity_well():
    fr = vortex_loop(96, 64, 8, cx=48, cy=40, r=34, sy=.42, arms=4, seed=1506)
    r = rng(1506)
    deb = [(r.uniform(0, TAU), r.random()) for _ in range(14)]
    for f, c in enumerate(fr):
        for (a, p0) in deb:
            p = (p0 + f / 8) % 1
            d = 40 * (1 - p)
            aa = a + p * 2.5
            c.dot(48 + math.cos(aa) * d, 40 + math.sin(aa) * d * .42 - p * 2, "M", 2 + int(p * 3), 2 if p < .5 else 1)
    return fr


# ================================================================== PROJECTILE (+9)
def _proj(name, ko, desc, variants, head, trail, seed, size=(32, 16), pivot=(25, 8), head_r=4.0, hx=None):
    @effect(name, "projectile", size, 14, ko, desc, variants, loop=True, pivot=pivot, hit=-1, anchor="projectile")
    def _fn():
        return projectile(size[0], size[1], 6, head=head, trail=trail, seed=seed, head_r=head_r, hx=hx)


_proj("proj_water", "물방울탄", "출렁이는 물방울 탄 + 물결 꼬리.", ["water", "ice", "mana"], "orb", "wave", 1601)
_proj("proj_acid", "산성탄", "끓는 독 방울 + 연기 꼬리.", ["poison", "nature", "dark"], "orb", "smoke", 1602, head_r=3.6)
_proj("proj_leaf", "나뭇잎 날", "빙글 도는 나뭇잎 + 반짝 꼬리.", ["nature", "heal", "pink", "earth"], "leaf", "sparkle", 1603)
_proj("proj_note", "음표탄", "통통 튀는 음표 + 물결 꼬리. 악기·음파 공격.", ["pink", "arcane", "gold", "mana"], "note", "wave", 1604)
_proj("proj_meteor_big", "대형 화염구", "커다란 불덩이 + 긴 불꼬리 (48px).", ["fire", "dark", "arcane", "ice"], "fire", "flame", 1605, size=(48, 24), pivot=(40, 12), head_r=6.5)


@effect("proj_star", "projectile", (32, 16), 14, "별탄", "빙글 도는 별 + 반짝 꼬리.", ["gold", "holy", "pink", "arcane"], loop=True, pivot=(25, 8), hit=-1, anchor="projectile")
def proj_star():
    fr = projectile(32, 16, 6, head="orb", trail="sparkle", seed=1606, head_r=1.5)
    sp = spinner(32, 16, 6, "star", cx=25, cy=8, size=5, blur=False)
    for c, s in zip(fr, sp):
        paste(c, s, 0, 0)
    return fr


@effect("proj_bubble", "projectile", (32, 16), 12, "거품탄", "흔들리며 떠가는 큰 거품.", ["water", "pink", "heal", "poison"], loop=True, pivot=(25, 8), hit=-1, anchor="projectile")
def proj_bubble():
    fr = frames_of(32, 16, 6)
    for f, c in enumerate(fr):
        y = 8 + math.sin(TAU * f / 6) * 1.2
        c.put(c.ring(25, y, 4.5, 1.0), "M", thr=0.2, lo=1, hi=3)
        c.dot(23, y - 2, "M", 0); c.dot(24, y - 3, "M", 1)
        for i in range(3):
            shape(c, "bubble", 16 - i * 5, 8 + math.sin(i * 2 + f) * 2, i / 3, "M", 1)
    return fr


@effect("proj_feather", "projectile", (32, 16), 14, "깃털탄", "날카롭게 날아가는 깃털 + 바람 줄.", ["holy", "steel", "dark", "fire"], loop=True, pivot=(26, 8), hit=-1, anchor="projectile")
def proj_feather():
    fr = frames_of(32, 16, 6)
    for f, c in enumerate(fr):
        c.icon("feather", 22, 8, flip=False)
        for i in range(3):
            x = 12 - ((i * 5 + f * 3) % 12)
            c.line(x, 5 + i * 3, x + 5, 5 + i * 3, "M", 3, 4)
    return fr


@effect("proj_crescent", "projectile", (32, 24), 16, "검기", "초승달 모양 기운이 날아감. 검기·참격파.", ["steel", "wind", "fire", "arcane"], loop=True, pivot=(26, 12), hit=-1, anchor="projectile")
def proj_crescent():
    from fx_attack import _crescent
    fr = frames_of(32, 24, 4)
    for f, c in enumerate(fr):
        _crescent(c, 16, 12, 11, -1.3, 1.3, 1, 0, 4.5, 1, sy=1, inner=True)
        for i in range(3):
            c.line(2, 6 + i * 6, 8 - (f + i) % 3 * 2, 6 + i * 6, "M", 3, 4)
    return fr


# ================================================================== ARROW (+9)
def _arrow_head(c, hx, hy, shaft=14, fletch=True, grp="M", glow=False):
    if glow:
        h, s = c.seg(hx - shaft, hy, hx, hy, .4, 1.4)
        c.put(h, "M", thr=0.2, lo=1, hi=4)
    c.line(hx - shaft, hy, hx, hy, "A", 2, 1)
    c.dot(hx + 1, hy, "M", 0); c.dot(hx, hy - 1, "M", 2); c.dot(hx, hy + 1, "M", 2); c.dot(hx - 1, hy - 2, "M", 3); c.dot(hx - 1, hy + 2, "M", 3)
    if fletch:
        c.dot(hx - shaft, hy - 1, "M", 2); c.dot(hx - shaft, hy + 1, "M", 2); c.dot(hx - shaft - 1, hy - 2, "M", 3); c.dot(hx - shaft - 1, hy + 2, "M", 3)


@effect("arrow_light", "arrow", (40, 16), 16, "빛의 화살", "빛나는 몸통의 화살 + 반짝 꼬리 (투사체).", ["holy", "arcane", "heal", "ice"], loop=True, pivot=(37, 8), hit=-1, anchor="projectile")
def arrow_light():
    fr = frames_of(40, 16, 6)
    for f, c in enumerate(fr):
        _arrow_head(c, 36, 8, shaft=16, glow=True)
        for i in range(5):
            d = 4 + ((i * 3.7 + f * 4) % 18)
            c.dot(20 - d, 8 + math.sin(i * 2 + f) * 2, "M", min(5, 1 + int(d / 5)))
    return fr


@effect("arrow_wind", "arrow", (40, 16), 16, "바람 화살", "회오리 바람을 두른 화살 (투사체).", ["wind", "steel", "nature"], loop=True, pivot=(37, 8), hit=-1, anchor="projectile")
def arrow_wind():
    fr = frames_of(40, 16, 6)
    for f, c in enumerate(fr):
        _arrow_head(c, 36, 8, shaft=16)
        for x in range(6, 32):
            ph = x * .55 - f * TAU / 6
            y = 8 + math.sin(ph) * 3.5 * (x - 6) / 26
            if math.cos(ph) > 0:
                c.dot(x, y, "M", 1 + (x < 14) * 2)
    return fr


@effect("arrow_whistle", "arrow", (40, 16), 16, "신호 화살", "날며 소리 파동을 남기는 화살 (투사체). 표적 지정·경보.", ["gold", "steel", "fire"], loop=True, pivot=(37, 8), hit=-1, anchor="projectile")
def arrow_whistle():
    fr = frames_of(40, 16, 6)
    for f, c in enumerate(fr):
        _arrow_head(c, 36, 8, shaft=14)
        for i in range(3):
            x = 20 - ((i * 7 + f * 2.5) % 20)
            c.put(c.ring(x, 8, 4 + (20 - x) * .1, .8, 1.6) * (c.X < x), "M", thr=0.35, lo=2 + i, hi=5)
    return fr


@effect("arrow_split", "arrow", (96, 48), 18, "분열 화살", "날아가던 화살이 가운데서 번쩍 → 세 갈래로 갈라짐.", ["steel", "gold", "arcane", "fire"], pivot=(4, 24), hit=6, anchor="center")
def arrow_split():
    fr = frames_of(96, 48, 12)
    for f, c in enumerate(fr):
        if f < 5:
            _arrow_head(c, 8 + f * 9, 24)
        else:
            t = f - 5
            if t < 2:
                c.put(c.star(48, 24, 9 - t * 3, 9 - t * 3, 1.3), "M", thr=0.15, lo=0, hi=2)
            for a in (-.35, 0, .35):
                d = 6 + t * 8
                hx = 48 + math.cos(a) * d; hy = 24 + math.sin(a) * d
                if hx < 94:
                    c.line(hx - math.cos(a) * 12, hy - math.sin(a) * 12, hx, hy, "A", 2, 1)
                    c.dot(hx, hy, "M", 0); c.dot(hx - math.cos(a), hy - math.sin(a), "M", 2)
    return fr


@effect("hunter_mark", "arrow", (32, 32), 10, "사냥꾼의 표식 (지속)", "대상 위에 조준선이 조여들며 깜빡 (반복). 표적 지정.", ["blood", "gold", "nature"], pivot=(16, 16), hit=-1, anchor="center", loop=True)
def hunter_mark():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        d = 11 + 2 * math.sin(TAU * f / 8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = 16 + sx * d, 16 + sy * d
                c.line(x, y, x - sx * 4, y, "M", 1, 2); c.line(x, y, x, y - sy * 4, "M", 1, 2)
        c.put(c.ring(16, 16, 5, .9), "M", thr=0.3, lo=1 if f < 4 else 3, hi=4)
        c.dot(15.5, 15.5, "M", 0)
    return fr


@effect("arrow_pin", "arrow", (48, 32), 16, "속박 화살", "발밑 둘레에 화살이 탁탁 꽂히고 빛 줄이 이어져 묶음.", ["steel", "nature", "arcane", "gold"], pivot=(24, 26), hit=6, anchor="feet")
def arrow_pin():
    fr = frames_of(48, 32, 14)
    spots = [(10, 26), (38, 26), (17, 29), (31, 29)]
    for f, c in enumerate(fr):
        for i, (x, y) in enumerate(spots):
            t = f - i * 1.5
            if t < 0:
                continue
            yy = y - 12 + min(12, t * 6)
            c.line(x - 3, yy - 9, x, yy, "A", 2, 1)
            c.dot(x - 3, yy - 9, "M", 2); c.dot(x - 4, yy - 9, "M", 3)
            if 2 <= t < 4:
                c.put(c.ring(x, y, 3, 1, .4), "M", thr=0.3, lo=1, hi=4)
        if f >= 7:
            for a, b in ((spots[0], spots[2]), (spots[2], spots[3]), (spots[3], spots[1])):
                c.line(a[0], a[1] - 2, b[0], b[1] - 2, "M", 1 if f % 2 else 2, 2)
    return fr


@effect("arrow_volley", "arrow", (96, 48), 18, "화살 일제 사격 착탄", "범위에 화살 여섯 발이 차례로 꽂힘 (짧은 화살비).", ["steel", "fire", "poison", "ice"], pivot=(48, 40), hit=3, anchor="area")
def arrow_volley():
    return rain(96, 48, 14, ground=40, count=7, kind="arrow", angle=.35, fall=28, fall_frames=3, impact="dust", seed=1707, spread=70)


@effect("arrow_explode", "arrow", (48, 48), 18, "폭발 화살 착탄", "꽂힌 화살이 번쩍 터지며 파편이 튐.", ["fire", "arcane", "electric", "poison"], pivot=(24, 28), hit=2, tags=["shake"])
def arrow_explode():
    from fx_attack import _explosion
    ex = _explosion(48, 48, 10, .75, 1708)
    fr = frames_of(48, 48, 12)
    for f, c in enumerate(fr):
        if f < 2:
            c.line(10, 20, 22, 27, "A", 2, 1); c.dot(23, 28, "M", 0)
            if f == 1:
                c.put(c.disc(24, 28, 4), "M", thr=0.05, lo=0, hi=1)
        else:
            paste(c, ex[min(9, f - 2)], 0, 0)
    return fr


@effect("bow_glow", "arrow", (32, 32), 12, "활 기 모으기 (지속)", "활시위를 당긴 채 빛이 감돌고 입자가 모여듦 (반복). 차지샷 대기.", ["holy", "arcane", "fire", "electric"],
        pivot=(12, 16), hit=-1, anchor="center", loop=True)
def bow_glow():
    fr = orb_loop(32, 32, 8, cx=12, cy=16, r=3.5, kind="plus", seed=1709, rings=False)
    for f, c in enumerate(fr):
        p = .5 + .5 * math.sin(TAU * f / 8)
        c.line(12, 6, 12, 26, "M", 1 if p > .5 else 2, 1 if p > .5 else 2)
        c.line(12, 16, 26, 16, "M", 3, 1)
    return fr


# ================================================================== CAST (+13)
@effect("cast_hand", "cast", (32, 32), 14, "손끝 마력 (지속)", "손끝으로 반짝이 입자가 모여들며 빛남 (반복). 시전 준비.", ["arcane", "fire", "electric", "holy", "heal"],
        pivot=(16, 16), hit=-1, anchor="center", loop=True)
def cast_hand():
    return orb_loop(32, 32, 8, r=3.0, kind="star", seed=1801, rings=True)


@effect("cast_book", "cast", (32, 32), 10, "마법서 (지속)", "펼친 책장이 펄럭이며 룬이 떠오름 (반복). 마법서 시전.", ["arcane", "holy", "dark", "fire"], pivot=(16, 22), hit=-1, anchor="center", loop=True)
def cast_book():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        for s in (-1, 1):
            pts = [(16, 26), (16 + s * 11, 24), (16 + s * 11, 15), (16, 17)]
            shaded(c, poly(c, pts), lo=1, hi=5)
        t = f / 8
        px = 16 + math.cos(t * math.pi) * 10
        c.line(16, 17, px, 16 - math.sin(t * math.pi) * 4, "M", 0, 1)
        c.icon(["rune1", "rune2", "rune3", "rune4"][f // 2], 16, 10 - (f % 2) * 2, dim=f % 2)
    return fr


@effect("cast_release", "cast", (48, 48), 22, "시전 발산", "모은 힘을 앞으로 쏘아내는 순간의 링 + 빛살. 기준점 = 손.", ["arcane", "fire", "electric", "holy"], pivot=(16, 24), hit=0)
def cast_release():
    fr = frames_of(48, 48, 9)
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.disc(16, 24, 7 - f * 2), "M", thr=0.05, lo=0, hi=1)
        for i in range(2):
            t = f - i * 2
            if 0 <= t < 6:
                c.put(c.ring(16 + t * 4, 24, 4 + t * 2.5, 1.3, sy=2.0) * (c.X > 14 + t * 4), "M", thr=0.3, lo=t // 2, hi=5)
        if f < 4:
            radial_lines(c, 16, 24, 6 + f * 3, 12 + f * 5, 8, rot=.4, i0=1, i1=3)
    return fr


@effect("cast_wind_up", "cast", (48, 48), 14, "기 모으기 (바람)", "몸 주변으로 바람이 휘감기며 점점 빨라짐 (반복).", ["wind", "steel", "arcane", "fire"], pivot=(24, 44), hit=-1, anchor="feet", loop=True)
def cast_wind_up():
    fr = frames_of(48, 48, 8)
    for f, c in enumerate(fr):
        for i in range(3):
            y = 14 + i * 11
            for j in range(10):
                a = TAU * (j / 22 + f / 8 + i * .3)
                x = 24 + math.cos(a) * (12 + i * 2)
                yy = y + math.sin(a) * 3
                c.dot(x, yy, "M", 1 + (math.sin(a) < 0) * 2 + j // 5)
        c.put(c.ring(24, 44, 12, 1.0, .35), "M", thr=0.3, lo=2, hi=4)
    return fr


@effect("cast_thunder", "cast", (SW, SH), 16, "뇌전 충전 (지속)", "몸 주위로 번개가 타닥타닥 튀며 충전 (반복).", ["electric", "holy", "arcane"], pivot=(16, SG), hit=-1, anchor="feet", loop=True)
def cast_thunder():
    fr = aura_loop(SW, SH, 8, ground=SG, body_w=9, height=36, kind="plus", count=6, base=True, seed=1805)
    for f, c in enumerate(fr):
        rr = np.random.default_rng(1805 + f)
        a = rr.uniform(0, TAU)
        x0, y0 = 16 + math.cos(a) * 12, 24 + math.sin(a) * 16
        draw_bolt(c, bolt_points(x0, y0, 16 + rr.uniform(-4, 4), 24 + rr.uniform(-8, 8), 4, 3, rr), core=0, glow=3, thick=False)
    return fr


@effect("cast_dark", "cast", (48, 48), 16, "암흑 응축", "검은 기운 줄기가 손끝으로 빨려 들어 구체가 됨.", ["dark", "blood", "poison", "arcane"], pivot=(24, 24), hit=10)
def cast_dark():
    r = rng(1806)
    ws = [(r.uniform(0, TAU), r.uniform(0, 4)) for _ in range(9)]
    fr = frames_of(48, 48, 14)
    for f, c in enumerate(fr):
        for (a, d) in ws:
            t = (f - d) / 8
            if 0 <= t <= 1:
                rad = 22 * (1 - t)
                for j in range(4):
                    rr_ = rad + j * 2
                    aa = a + j * .15 + t * 1.2
                    c.dot(24 + math.cos(aa) * rr_, 24 + math.sin(aa) * rr_, "M", 2 + j)
        k = min(1, f / 10)
        c.put(c.disc(24, 24, 1 + 6 * k), "M", thr=0.1, lo=1, hi=5)
        if f >= 10:
            c.put(c.ring(24, 24, 8 + (f - 10) * 3, 1.2), "M", thr=0.3, lo=f - 10, hi=5)
    return fr


@effect("cast_prayer", "cast", (SW, 64), 12, "기도", "머리 위로 빛이 내려오고 깃털이 살랑. 신성 시전.", ["holy", "gold", "heal"], pivot=(16, 58), hit=6, anchor="feet")
def cast_prayer():
    fr = frames_of(SW, 64, 12)
    for f, c in enumerate(fr):
        k = min(1, f / 4)
        h = np.clip(1 - np.abs(c.X - 16) / (5 * k + .4), 0, 1) * (c.Y < 30) * np.clip(c.Y / 30, 0, 1)
        c.put(h, "M", thr=0.2, lo=0, hi=3)
        c.put(c.ring(16, 18, 6, 1.0, .35), "M", thr=0.3, lo=1, hi=3)
        for i in range(2):
            c.icon("feather", 8 + i * 16, 10 + ((f * 2 + i * 9) % 30), flip=i == 1, dim=1)
    return fr


@effect("cast_elements", "cast", (48, 32), 10, "원소 구슬 (지속)", "세 가지 색 구슬이 몸 주위를 돎 (반복). 원소 조합 시전.", ["fire", "arcane", "heal", "electric"], pivot=(24, 16), hit=-1, anchor="center", loop=True)
def cast_elements():
    fr = frames_of(48, 32, 8)
    for f, c in enumerate(fr):
        items = []
        for i, grp in enumerate(("M", "A", "S")):
            a = TAU * (i / 3 + f / 8)
            items.append((math.sin(a), 24 + math.cos(a) * 15, 16 + math.sin(a) * 5, grp))
        for depth, x, y, grp in sorted(items):
            lo = 0 if depth > 0 else 1
            c.put(c.disc(x, y, 3.2), grp, thr=0.1, lo=lo, hi=3 if grp != "M" else 4)
    return fr


@effect("cast_seal", "cast", (32, 32), 16, "인 맺기", "손 앞에 네모 문양이 획마다 그려지고 번쩍. 닌자 술법·부적.", ["arcane", "fire", "holy", "dark"], pivot=(16, 16), hit=8)
def cast_seal():
    fr = frames_of(32, 32, 12)
    segs = [((6, 6), (26, 6)), ((26, 6), (26, 26)), ((26, 26), (6, 26)), ((6, 26), (6, 6)), ((6, 6), (26, 26)), ((26, 6), (6, 26))]
    for f, c in enumerate(fr):
        n = min(len(segs), f)
        for i, (a, b) in enumerate(segs[:n]):
            c.line(a[0], a[1], b[0], b[1], "M", 1 if i == n - 1 else 2, 2)
        if f >= 6:
            c.put(c.ring(16, 16, 6, 1.0), "M", thr=0.3, lo=1, hi=3)
        if f == 8:
            c.put(c.disc(16, 16, 12), "M", thr=0.05, lo=0, hi=1)
        if f > 8:
            dim(c, f - 8)
    return fr


@effect("cast_cancel", "cast", (32, 32), 18, "시전 취소", "모이던 빛이 X 표시와 함께 연기로 흩어짐. 시전 방해·실패.", ["smoke", "blood", "arcane"], pivot=(16, 16), hit=0)
def cast_cancel():
    fr = puffs(32, 32, 10, count=5, spread=7, rise=.4, r0=2, r1=5, seed=1810)
    for f, c in enumerate(fr):
        if f < 6:
            c.icon("xmark", 16 + [0, -1, 1, -1, 1, 0][f], 16, dim=max(0, f - 3))
    return fr


@effect("cast_complete", "cast", (48, 48), 22, "시전 완료", "번쩍! 링 두 개가 퍼지며 빛살. 시전이 끝난 순간.", ["arcane", "holy", "fire", "heal"], pivot=(24, 24), hit=0)
def cast_complete():
    fr = burst(48, 48, 9, flash=6, star=16, ring=(8, 22), sparks=0, sparkles=4, seed=1811)
    for f, c in enumerate(fr):
        if 2 <= f <= 6:
            c.put(c.ring(24, 24, 4 + (f - 2) * 3, 1.0), "A", thr=0.3, lo=f - 2, hi=3)
    return fr


@effect("cast_ground", "cast", (64, 32), 10, "발밑 문양 (지속)", "발밑에서 각진 문양이 천천히 돎 (반복). 시전 중 표시.", ["arcane", "fire", "holy", "dark", "heal"], pivot=(32, 18), hit=-1, anchor="feet", loop=True)
def cast_ground():
    return magic_circle(64, 32, 12, cx=32, cy=18, r=26, sy=.38, mode="loop", sides=4, runes=4, seed=1812)


@effect("cast_skyward", "cast", (SW, 80), 16, "하늘로 빛줄기", "손을 들어 하늘로 빛기둥을 쏘아 올림. 소환·신호·궁극기 시작.", ["holy", "arcane", "fire", "electric"], pivot=(16, 74), hit=3, anchor="feet")
def cast_skyward():
    fr = frames_of(SW, 80, 12)
    for f, c in enumerate(fr):
        top = 74 - 74 * min(1, (f + 1) / 3)
        w = [2, 4, 5, 4.5, 4, 3.5, 3, 2.5, 2, 1.5, 1, .6][f]
        h = np.clip(1 - np.abs(c.X - 16) / w, 0, 1) * (c.Y >= top) * (c.Y < 72)
        c.put(h, "M", thr=0.15, lo=0, hi=4)
        if f < 5:
            c.put(c.ring(16, 72, 4 + f * 2.5, 1.2, .35), "M", thr=0.3, lo=f, hi=5)
        if 2 <= f <= 6:
            c.sparkle(16, max(2, top + 2), 2, "M", 0)
    return fr


# ================================================================== MOVE (+11)
@effect("roll_dust", "move", (64, 32), 18, "구르기", "구르며 남는 먼지 원 + 잔상 호. 회피 구르기 (오른쪽 기준).", ["earth", "smoke", "wind"], pivot=(48, 28), hit=0, anchor="feet")
def roll_dust():
    fr = dash_dust(64, 32, 10, ground=28, x0=46, count=6, seed=1901, lines=False)
    for f, c in enumerate(fr):
        if f < 6:
            a0 = f * 1.2
            for i in range(6):
                a = a0 + i * .45
                c.dot(48 - f * 3 + math.cos(a) * 8, 20 + math.sin(a) * 8, "M", 2 + i // 2)
    return fr


@effect("slide_dust", "move", (64, 24), 18, "슬라이딩", "바닥을 긁으며 미끄러질 때 길게 튀는 먼지·불똥.", ["earth", "smoke", "fire"], pivot=(52, 20), hit=0, anchor="feet")
def slide_dust():
    r = rng(1902)
    fr = frames_of(64, 24, 10)
    sp = []
    for f, c in enumerate(fr):
        puff_layer(c, [(52 - i * 8 - f * 1.5, 18 - i * .6, 2 + i * .7) for i in range(5)], "S", dissolve=max(0, f / 9 - .2), seed=f)
        if f < 6:
            for _ in range(2):
                sp.append(Particle(52, 20, -r.uniform(1.5, 3), -r.uniform(.3, 1.2), 4, g=.15))
        for p in sp:
            if p.alive:
                draw_streak(c, p, "M", .8, 1, 3)
                p.step()
    return fr


@effect("wall_kick", "move", (32, 48), 18, "벽 차기", "벽(왼쪽)에 발을 디딜 때 튀는 먼지 + 충격 반원.", ["earth", "smoke", "steel"], pivot=(4, 24), hit=0, anchor="center")
def wall_kick():
    fr = frames_of(32, 48, 9)
    for f, c in enumerate(fr):
        if f < 5:
            c.put(c.ring(4, 24, 4 + f * 3, 1.3, 1.6) * (c.X > 4), "M", thr=0.3, lo=f, hi=5)
        puff_layer(c, [(6 + f * 1.2, 24 + s * (3 + f * 2), 2 + f * .4) for s in (-1, 1)], "S", dissolve=max(0, f / 8 - .3), seed=f)
    return fr


@effect("double_jump", "move", (48, 24), 20, "2단 점프", "공중에서 발밑에 빛 고리가 퍼지며 깃털·별 조각. 공중 도약.", ["holy", "wind", "arcane", "gold"], pivot=(24, 10), hit=0, anchor="feet")
def double_jump():
    fr = frames_of(48, 24, 9)
    r = rng(1904)
    bits = [(r.uniform(-1, 1), r.uniform(.3, 1)) for _ in range(6)]
    for f, c in enumerate(fr):
        if f < 6:
            c.put(c.ring(24, 10, 4 + f * 3.4, 1.3, .38), "M", thr=0.3, lo=f // 2, hi=5)
        for (vx, vy) in bits:
            shape(c, "plus", 24 + vx * f * 3, 10 + vy * f * 1.4, f / 9, "M", 0)
    return fr


@effect("afterimage", "move", (64, 48), 18, "잔상 대시", "몸 크기 잔상 세 겹이 뒤로 남았다 사라짐 (오른쪽 기준).", ["steel", "arcane", "blood", "wind"], pivot=(52, 44), hit=0, anchor="feet")
def afterimage():
    fr = frames_of(64, 48, 10)
    for f, c in enumerate(fr):
        for i in range(3):
            x = 50 - i * 16 - f * 1.2
            d = 1 + i + f // 3
            if d > 5:
                continue
            body = rrect_ring(c, x, 28, 11, 30, 5, 1.0)
            head = c.ring(x, 11, 4.2, 1.0)
            c.put(np.maximum(body, head), "M", thr=0.3, lo=min(5, d), hi=5)
            c.put(np.where((rrect_ring(c, x, 28, 11, 30, 5, 5) > 0) & ((c.X.astype(int) + c.Y.astype(int) + i) % 3 == 0), .5, 0), "M", thr=0.2, lo=min(5, d + 1), hi=5, under=True)
        for k in range(3):
            y = 16 + k * 10
            c.line(2, y, 14 - f, y, "M", 4, 3)
    return fr


@effect("water_step", "move", (32, 16), 16, "물 발걸음", "얕은 물을 밟을 때 퍼지는 물결 + 물방울.", ["water", "ice", "poison"], pivot=(16, 10), hit=0, anchor="feet")
def water_step():
    fr = frames_of(32, 16, 9)
    r = rng(1906)
    dr = [Particle(16, 10, r.uniform(-1, 1), -r.uniform(1.2, 2), 6, g=.4) for _ in range(5)]
    for f, c in enumerate(fr):
        c.put(c.ring(16, 11, 3 + f * 1.4, 1.0, .35), "M", thr=0.3, lo=1 + f // 3, hi=5)
        for p in dr:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3))
                p.step()
    return fr


@effect("grass_step", "move", (32, 16), 14, "풀숲 바스락", "풀을 헤칠 때 잎사귀가 살짝 튐.", ["nature", "earth", "heal"], pivot=(16, 12), hit=0, anchor="feet")
def grass_step():
    fr = frames_of(32, 16, 9)
    for f, c in enumerate(fr):
        for i, x in enumerate((9, 13, 19, 23)):
            sway = math.sin(f * .9 + i) * (2 - f / 5)
            c.line(x, 13, x + sway, 7, "M", 3, 2)
        for s in (-1, 1):
            if f < 7:
                c.icon("leaf", 16 + s * f * 1.6, 8 - f * .8 + f * f * .1, flip=s < 0, dim=max(0, f - 4))
    return fr


@effect("snow_step", "move", (32, 16), 14, "눈 발자국", "눈을 밟을 때 하얀 가루가 퐁.", ["ice", "holy", "steel"], pivot=(16, 12), hit=0, anchor="feet")
def snow_step():
    fr = puffs(32, 16, 8, cx=16, cy=11, count=5, spread=6, rise=.2, r0=1.5, r1=3.5, seed=1908, grp="M")
    return fr


@effect("skid_stop", "move", (48, 24), 18, "급정거", "발 앞쪽으로 먼지가 확 밀려나고 불똥 몇 개. 브레이크.", ["earth", "smoke", "fire"], pivot=(18, 20), hit=0, anchor="feet")
def skid_stop():
    r = rng(1909)
    fr = frames_of(48, 24, 10)
    sp = [Particle(20, 20, r.uniform(1.5, 3), -r.uniform(.5, 1.8), 5, g=.2) for _ in range(5)]
    for f, c in enumerate(fr):
        puff_layer(c, [(20 + f * 2.5 + i * 4, 18 - i, 2 + f * .4) for i in range(3)], "S", dissolve=max(0, f / 9 - .3), seed=f)
        for p in sp:
            if p.alive:
                draw_streak(c, p, "M", .8, 1, 3)
                p.step()
    return fr


@effect("shadow_step", "move", (32, 48), 18, "그림자 이동", "발밑 그림자 웅덩이로 쑥 꺼졌다가 연기 꼬리. 그림자 순간이동.", ["dark", "smoke", "blood"], pivot=(16, 42), hit=4, anchor="feet")
def shadow_step():
    fr = frames_of(32, 48, 12)
    for f, c in enumerate(fr):
        k = min(1, f / 3) * (1 if f < 9 else (12 - f) / 3)
        c.put(c.disc(16, 42, 11 * k, .3), "M", thr=0.1, lo=4, hi=5)
        if 2 <= f <= 9:
            for i in range(4):
                x = 10 + i * 4
                y = 42 - ((i * 7 + f * 4) % 24)
                c.put(c.disc(x, y, 2.4 - (42 - y) / 14), "M", thr=0.2, lo=3, hi=5)
    return fr


@effect("wing_flap", "move", (48, 32), 16, "날갯짓", "양옆으로 깃털이 흩날리고 바람 줄. 날기·활공.", ["holy", "dark", "steel", "fire"], pivot=(24, 16), hit=0, anchor="center")
def wing_flap():
    r = rng(1911)
    fe = [Particle(24 + s * 6, 16, s * r.uniform(1, 2), r.uniform(-.5, .8), 10, g=.08, drag=.92) for s in (-1, 1, -1, 1, -1, 1)]
    fr = frames_of(48, 32, 12)
    for f, c in enumerate(fr):
        if f < 4:
            for s in (-1, 1):
                c.line(24 + s * 4, 16, 24 + s * (14 + f * 2), 10 + f * 4, "M", 1, 3)
        for i, p in enumerate(fe):
            if p.alive:
                c.icon("feather", p.x, p.y, flip=i % 2 == 0, dim=max(0, int(p.k * 4) - 1))
                p.step()
    return fr


# ================================================================== DEATH (+14)
@effect("shatter_death", "death", (48, 48), 16, "산산조각", "몸이 얼음·유리처럼 금 가며 깨져 파편이 흩어짐.", ["ice", "steel", "arcane", "holy"], pivot=(24, 44), hit=4, anchor="feet")
def shatter_death():
    r = rng(2001)
    sh = []
    fr = frames_of(48, 48, 14)
    for f, c in enumerate(fr):
        if f < 4:
            m = (np.abs(c.X - 24) < 8) & (c.Y > 12) & (c.Y < 44)
            c.put(m * .6, "M", thr=0.1, lo=2, hi=3)
            for i in range(f + 1):
                a = i * 1.9
                c.line(24, 28, 24 + math.cos(a) * 9, 28 + math.sin(a) * 14, "M", 0, 1)
        if f == 4:
            for _ in range(14):
                a = r.uniform(0, TAU); sp = r.uniform(1, 3)
                sh.append(Particle(24 + r.uniform(-6, 6), 28 + r.uniform(-12, 12), math.cos(a) * sp, math.sin(a) * sp - 1, 9, g=.25, size=int(r.integers(1, 3))))
            c.put(c.disc(24, 28, 12, 1.5), "M", thr=0.05, lo=0, hi=1)
        for p in sh:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 4), p.size)
                p.step()
    return fr


@effect("burn_death", "death", (32, 48), 14, "타서 재가 됨", "몸이 불길에 휩싸였다가 재가 되어 위로 흩날림.", ["fire", "dark", "holy"], pivot=(16, 44), hit=-1, anchor="feet")
def burn_death():
    nz = Noise(2002, 32, 8)
    r = rng(2002)
    ash = [(r.uniform(6, 26), r.uniform(10, 40), r.uniform(.5, 1.5)) for _ in range(14)]
    fr = frames_of(32, 48, 14)
    for f, c in enumerate(fr):
        k = 1 - max(0, f - 5) / 8
        if k > 0:
            c.put(flame_field(c, 6, 26, 44, 34 * k, f, 8, nz), "M", thr=0.25, lo=0, hi=5)
        if f >= 5:
            for (x, y, sp) in ash:
                yy = y - (f - 5) * 3 * sp
                if yy > 0:
                    c.dot(x + math.sin(f + y) * 2, yy, "S", 1 + (f > 10))
    return fr


@effect("shock_death", "death", (32, 48), 18, "감전사", "번개에 지지직 — 해골이 번쩍번쩍 비치고 연기.", ["electric", "holy", "dark"], pivot=(16, 44), hit=-1, anchor="feet")
def shock_death():
    fr = frames_of(32, 48, 12)
    for f, c in enumerate(fr):
        rr = np.random.default_rng(2003 + f)
        if f < 8:
            draw_bolt(c, bolt_points(16 + rr.uniform(-6, 6), 2, 16 + rr.uniform(-4, 4), 40, 6, 5, rr), core=0, glow=3)
            if f % 2 == 0:
                c.icon("skull", 16, 22, scale=2)
        else:
            puff_layer(c, [(16 + s * 4, 30 - (f - 8) * 4, 3 + (f - 8)) for s in (-1, 1)], "S", dissolve=(f - 8) / 4, seed=f)
    return fr


@effect("stone_crumble", "death", (48, 48), 14, "석화 붕괴", "몸이 회색 돌로 굳었다가 와르르 무너져 돌무더기.", ["rock", "earth", "smoke"], pivot=(24, 44), hit=5, anchor="feet")
def stone_crumble():
    r = rng(2004)
    rocks = []
    fr = frames_of(48, 48, 14)
    for f, c in enumerate(fr):
        if f < 5:
            m = poly(c, [(17, 44), (16, 18), (24, 10), (32, 18), (31, 44)])
            shaded(c, m, lo=1, hi=5)
            if f >= 2:
                c.line(22, 14, 26, 30, "M", 5, 5); c.line(26, 30, 21, 40, "M", 5, 5)
        if f == 5:
            for _ in range(12):
                rocks.append(Particle(24 + r.uniform(-7, 7), r.uniform(14, 40), r.uniform(-1.4, 1.4), r.uniform(-1.5, 0), 20, g=.35, size=int(r.integers(2, 4))))
        for p in rocks:
            if p.y >= 44 and p.vy > 0:
                p.y = 44 - p.size; p.vy = 0; p.vx *= .5
            c.dot(p.x, p.y, "M", 2 + (p.size == 2), p.size)
            p.step()
        if 5 <= f <= 9:
            puff_layer(c, [(24 + s * (6 + (f - 5) * 3), 40, 3 + (f - 5)) for s in (-1, 1)], "S", dissolve=(f - 5) / 4, seed=f)
    return fr


@effect("melt_death", "death", (32, 48), 12, "녹아내림", "몸이 아래로 줄줄 흘러내려 웅덩이가 됨. 슬라임·언데드.", ["poison", "water", "dark", "blood"], pivot=(16, 44), hit=-1, anchor="feet")
def melt_death():
    fr = frames_of(32, 48, 12)
    for f, c in enumerate(fr):
        k = f / 11
        top = 12 + k * 30
        w = 7 + k * 8
        m = (np.abs(c.X - 16) < w * (0.6 + .4 * np.clip((c.Y - top) / max(1, 44 - top), 0, 1))) & (c.Y > top) & (c.Y < 45)
        drip = (np.sin(c.X * 1.3) > .4) & (c.Y > top) & (c.Y < top + 6 + k * 6) & (np.abs(c.X - 16) < w + 2)
        c.put((m | drip) * 1.0 * (0.6 + .4 * (c.Y < top + 3)), "M", thr=0.1, lo=1, hi=4)
        c.put(c.disc(16, 44, w + 2, .25), "M", thr=0.2, lo=3, hi=5, under=True)
    return fr


@effect("coin_death", "death", (48, 48), 16, "동전 쏟고 사라짐", "펑 연기 + 동전이 튀어나와 통통 튐. 몬스터 처치 보상 겸용.", ["gold", "smoke", "pink"], pivot=(24, 40), hit=0, anchor="feet")
def coin_death():
    r = rng(2006)
    COIN = ["coin0", "coin1", "coin2", "coin3", "coin2", "coin1"]
    cs = [[24, 34, r.uniform(-2, 2), r.uniform(-4, -2.5), int(r.integers(0, 6))] for _ in range(6)]
    sm = puffs(48, 48, 14, cx=24, cy=32, count=6, spread=10, rise=.6, r0=3, r1=7, seed=2006, flash=True)
    for f, c in enumerate(sm):
        for co in cs:
            co[0] += co[2]; co[1] += co[3]; co[3] += .45
            if co[1] > 42:
                co[1] = 42; co[3] = -co[3] * .4; co[2] *= .6
            c.icon(COIN[(co[4] + f) % 6], co[0], co[1])
    return sm


@effect("sparkle_fade", "death", (32, 48), 12, "반짝이며 사라짐", "몸 자리가 반짝이 가루로 바뀌어 위로 사라짐. 귀여운 퇴장·소환 해제.", ["holy", "pink", "arcane", "gold"], pivot=(16, 44), hit=-1, anchor="feet")
def sparkle_fade():
    r = rng(2007)
    pts = [(r.uniform(8, 24), r.uniform(12, 42), int(r.integers(0, 6))) for _ in range(16)]
    fr = frames_of(32, 48, 14)
    for f, c in enumerate(fr):
        for (x, y, t0) in pts:
            t = f - t0
            if 0 <= t < 8:
                c.sparkle(x, y - t * 2.5, [1, 2, 1, 1, 0, 0, 0, 0][t], "M", min(5, t // 2))
    return fr


@effect("pixel_burst", "death", (48, 48), 18, "픽셀 폭발", "몸이 네모 픽셀 조각으로 팍 흩어짐. 레트로 게임 사망.", ["steel", "fire", "heal", "arcane"], pivot=(24, 40), hit=0, anchor="feet")
def pixel_burst():
    r = rng(2008)
    ps = [Particle(24 + r.uniform(-6, 6), 28 + r.uniform(-10, 10), r.uniform(-2.5, 2.5), r.uniform(-3, .5), 12, g=.2, size=int(r.integers(2, 4))) for _ in range(20)]
    fr = frames_of(48, 48, 12)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 28, 10, 1.5), "M", thr=0.05, lo=0, hi=1)
        for p in ps:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 4), p.size)
                p.step()
    return fr


@effect("boss_death", "death", (96, 96), 16, "보스 격파", "몸 곳곳에서 폭발이 연달아 터지다 마지막 대폭발 + 섬광.", ["fire", "arcane", "dark", "electric"], pivot=(48, 80), hit=-1, anchor="feet", tags=["shake"])
def boss_death():
    from fx_attack import _explosion
    small = _explosion(32, 32, 10, .5, 2009)
    big = _explosion(96, 96, 14, 1.5, 2010)
    spots = [(40, 40, 0), (60, 56, 2), (34, 64, 4), (58, 30, 5), (48, 50, 7), (66, 70, 8)]
    fr = frames_of(96, 96, 26)
    for f, c in enumerate(fr):
        for (x, y, t0) in spots:
            stamp(c, small, x, y, f - t0, (16, 19))
        if f >= 12:
            paste(c, big[min(13, f - 12)], 0, 0)
        if f == 12:
            c.put(c.disc(48, 56, 40), "M", thr=0.02, lo=0, hi=0)
    return fr


@effect("ascend_death", "death", (32, 80), 12, "승천", "빛기둥 속으로 작은 영혼이 날개를 달고 올라감.", ["holy", "mana", "gold"], pivot=(16, 74), hit=-1, anchor="feet")
def ascend_death():
    fr = frames_of(32, 80, 16)
    for f, c in enumerate(fr):
        k = min(1, f / 3) * (1 if f < 13 else (16 - f) / 3)
        c.put(np.clip(1 - np.abs(c.X - 16) / (7 * k + .4), 0, 1) * (c.Y < 75) * .8, "M", thr=0.25, lo=1, hi=4, dither=.1)
        y = 66 - f * 4
        if y > 4:
            c.icon("ghost", 16, y, dim=max(0, f - 12))
            for s in (-1, 1):
                c.icon("feather", 16 + s * 6, y - 1 - (f % 2), flip=s < 0)
    return fr


@effect("slime_splat", "death", (48, 32), 18, "슬라임 터짐", "말랑한 몸이 납작하게 퍼지며 방울이 튀고 웅덩이로 남음.", ["poison", "water", "pink", "blood"], pivot=(24, 26), hit=0, anchor="feet")
def slime_splat():
    r = rng(2012)
    gl = [Particle(24, 20, r.uniform(-2.4, 2.4), -r.uniform(1.5, 3), 8, g=.35, size=2) for _ in range(8)]
    fr = frames_of(48, 32, 12)
    for f, c in enumerate(fr):
        w = 9 + min(f, 4) * 3
        h = max(2, 9 - f * 1.6)
        c.put(c.disc(24, 26 - h / 2, w, h / w), "M", thr=0.08, lo=1, hi=4)
        c.dot(20, 24 - h / 2, "M", 0)
        for p in gl:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3), p.size)
                p.step()
    return fr


@effect("bone_pile", "death", (32, 32), 14, "뼈 무더기", "와르르 쓰러진 자리에 뼈와 해골이 툭 떨어짐. 스켈레톤 사망.", ["rock", "holy", "smoke"], pivot=(16, 26), hit=2, anchor="feet")
def bone_pile():
    items = [("bone", 9, 0), ("bone", 23, 1), ("skull", 16, 3), ("bone", 13, 2)]
    fr = frames_of(32, 32, 12)
    for f, c in enumerate(fr):
        for i, (ic, x, d) in enumerate(items):
            t = f - d
            if t < 0:
                continue
            y = min(25 - (ic == "skull") * 3 - i % 2, 4 + t * 7)
            c.icon(ic, x, y, flip=i % 2 == 1)
        if 4 <= f <= 8:
            puff_layer(c, [(16 + s * (4 + (f - 4) * 2), 26, 2 + (f - 4) * .6) for s in (-1, 1)], "S", dissolve=(f - 4) / 4, seed=f)
    return fr


@effect("petal_death", "death", (48, 48), 12, "꽃잎 흩날림", "몸이 꽃잎으로 흩어져 바람에 날아감. 요정·식물형 적.", ["pink", "nature", "holy"], pivot=(24, 44), hit=-1, anchor="feet")
def petal_death():
    r = rng(2014)
    ps = [Particle(24 + r.uniform(-6, 6), r.uniform(14, 42), r.uniform(.6, 1.8), -r.uniform(.2, 1.2), 14, drag=.98) for _ in range(14)]
    fr = frames_of(48, 48, 14)
    for f, c in enumerate(fr):
        for i, p in enumerate(ps):
            if p.alive:
                c.icon("flower" if i % 3 == 0 else "leaf", p.x + math.sin(f + i) * 1.5, p.y, flip=i % 2 == 1, dim=max(0, int(p.k * 4) - 1))
                p.step()
    return fr


@effect("mech_death", "death", (48, 48), 16, "기계 고장 폭발", "불꽃이 튀고 연기가 나다 펑 — 톱니·나사가 튀어나옴. 로봇·기계 적.", ["steel", "fire", "electric"], pivot=(24, 40), hit=6, anchor="feet")
def mech_death():
    from fx_attack import _explosion
    ex = _explosion(48, 48, 10, .75, 2015)
    r = rng(2015)
    gears = []
    fr = frames_of(48, 48, 16)
    for f, c in enumerate(fr):
        if f < 6:
            if f % 2 == 0:
                c.sparkle(24 + r.uniform(-8, 8), 26 + r.uniform(-8, 8), 2, "A", 0)
            puff_layer(c, [(24, 20 - f * 2, 2 + f * .5)], "S", dissolve=0, seed=f)
        else:
            paste(c, ex[min(9, f - 6)], 0, 0)
            if f == 6:
                for _ in range(4):
                    a = -math.pi / 2 + r.uniform(-1.2, 1.2)
                    gears.append(Particle(24, 28, math.cos(a) * 2, math.sin(a) * 3, 10, g=.3))
            for p in gears:
                if p.alive:
                    c.icon("gear", p.x, p.y, dim=max(0, int(p.k * 3) - 1))
                    p.step()
    return fr
