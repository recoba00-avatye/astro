"""v4: seven more weapon families x 20 effects: spear, blunt(axe/hammer/mace), dagger, fist, staff, scythe/whip, throw."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import (TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs, pillar, spikes, nova, rain, aura_loop,
                     tick_pop, cloud_loop, orbit_loop, bob_loop, projectile)
from fx_elements import flame_field, bolt_points, draw_bolt
from fx_attack import _crescent, _explosion
from kit import (sweep, thrust, smash, whip, spinner, beam, cone, orb_loop, paste, stamp, dim, radial_lines, poly, rot_pts,
                 shaded, sched, ease_in)
from recipes import magic_circle

STEEL = ["steel", "gold", "fire", "ice", "electric"]


def merge(*lists):
    n = max(len(l) for l in lists)
    W, H = lists[0][0].w, lists[0][0].h
    out = frames_of(W, H, n)
    for l in lists:
        for i, c in enumerate(l):
            paste(out[i], c, 0, 0)
    return out


def delay(fr, d):
    W, H = fr[0].w, fr[0].h
    return frames_of(W, H, d) + fr


def impact_star(W, H, n=8, cx=None, cy=None, size=8, rays=8, sparks=6, seed=1, ring=True, stars=0, grp="M"):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    return burst(W, H, n, cx=cx, cy=cy, flash=size * .45, star=size, ring=(size * .5, size * 1.4) if ring else None, sparks=sparks,
                 sparkles=stars, seed=seed, spark_kind="streak")


# ================================================================== SPEAR
def _sp(name, ko, desc, size, fps, pivot, hit=2, anchor="center", variants=STEEL, loop=False, tags=()):
    return effect(name, "spear", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_sp("spear_thrust", "창 찌르기", "길게 뻗는 창 끝 섬광 + 속도선 + 끝 불꽃 (오른쪽, 기준점 = 손).", (64, 32), 24, (4, 16))
def spear_thrust():
    return thrust(64, 32, 9, y=16, x0=4, x1=58, w=3.2, seed=3001)


@_sp("spear_triple", "3연 찌르기", "높이를 바꿔 빠르게 세 번 찌름.", (64, 40), 24, (4, 20), hit=2)
def spear_triple():
    return thrust(64, 40, 12, y=20, x0=4, x1=58, w=2.8, count=3, gap=2, ys=[20, 12, 28], seed=3002)


@_sp("spear_flurry", "난무 찌르기", "여섯 번 연달아 찌르는 창끝 소나기.", (64, 48), 26, (4, 24), hit=2)
def spear_flurry():
    return thrust(64, 48, 15, y=24, x0=4, x1=58, w=2.4, count=6, gap=1, ys=[24, 14, 32, 19, 36, 10], seed=3003, lines=False)


@_sp("spear_sweep", "창 휩쓸기", "넓고 납작한 반원으로 앞을 쓸어버림.", (80, 48), 24, (40, 28), hit=3)
def spear_sweep():
    return sweep(80, 48, 10, cx=40, cy=28, R=36, a0=-2.9, a1=.3, sy=.45, wmax=9, sparks=6, seed=3004)


@_sp("spear_spin", "회전창", "창을 크게 한 바퀴 돌려 주변을 벰.", (64, 48), 24, (32, 26), hit=3)
def spear_spin():
    return sweep(64, 48, 11, cx=32, cy=26, R=28, a0=-3.4, a1=2.7, sy=.45, wmax=6, inner=False, seed=3005)


@_sp("spear_charge", "돌진 찌르기", "길게 돌진하며 찌르는 일직선 + 충격파 (96px).", (96, 32), 24, (4, 16), hit=3)
def spear_charge():
    fr = thrust(96, 32, 11, y=16, x0=4, x1=90, w=3.6, seed=3006, wave=True)
    for f, c in enumerate(fr):
        if f < 7:
            for k in range(5):
                y = 4 + k * 6
                c.line(2, y, 2 + f * 9 - k * 4, y, "M", 4, 3)
    return fr


@_sp("spear_drill", "드릴 찌르기", "창 주위를 나선 고리가 감싸며 파고드는 찌르기.", (64, 32), 24, (4, 16), hit=3)
def spear_drill():
    fr = thrust(64, 32, 10, y=16, x0=4, x1=58, w=3.0, seed=3007)
    for f, c in enumerate(fr):
        if 1 <= f <= 6:
            for i in range(6):
                x = 14 + i * 7 + (f % 2) * 3
                if x < 4 + 54 * min(1, f / 2):
                    c.put(c.ring(x, 16, 4.5 - i * .3, .8, sy=2.4) * ((c.X - x) * (1 if (i + f) % 2 else -1) > 0), "M", thr=0.3, lo=1, hi=4)
    return fr


@_sp("spear_dive", "도약 내려찍기", "하늘에서 창을 아래로 꽂아 바닥이 갈라짐 (기준점 = 착지점).", (48, 80), 22, (24, 72), hit=4, anchor="feet", tags=["shake"])
def spear_dive():
    sm = smash(48, 80, 12, cx=24, gy=72, power=.9, arc=False, seed=3008)
    fr = frames_of(48, 80, 16)
    for f, c in enumerate(fr):
        if f < 4:
            tip = 20 + f * 17
            h, s = c.seg(24, max(0, tip - 40), 24, tip, .6, 3.2)
            c.put(h, "M", thr=0.15, lo=0, hi=3)
            c.put(c.star(24, tip, 3, 6, .9), "M", thr=0.2, lo=0, hi=1)
        else:
            stamp(c, sm, 24, 72, f - 2, (24, 72))
            if f < 7:
                c.line(24, 72 - 30 + (f - 4) * 4, 24, 72, "M", 2, 0)
    return fr


@_sp("spear_throw", "투창", "날아가는 창 (투사체 48px). 끝이 번뜩이고 바람 꼬리.", (48, 16), 16, (45, 8), hit=-1, anchor="projectile", loop=True)
def spear_throw():
    fr = frames_of(48, 16, 6)
    for f, c in enumerate(fr):
        c.line(14, 8, 40, 8, "A", 2, 1)
        c.line(14, 9, 38, 9, "A", 3, 3)
        for i in range(5):
            c.line(46 - i, 8 - i * .6, 46 - i, 8 + i * .6, "M", i // 2, i // 2 + 1)
        c.dot(46, 8, "M", 0)
        for i in range(3):
            x = 12 - ((i * 4 + f * 3) % 12)
            c.line(x, 5 + i * 3, x + 5, 5 + i * 3, "M", 3, 4)
        if f % 3 == 0:
            c.sparkle(44, 6, 1, "M", 0)
    return fr


@_sp("spear_stuck", "창 꽂힘", "땅에 비스듬히 꽂혀 부르르 떨리는 창 + 먼지.", (32, 48), 18, (16, 42), hit=0, anchor="feet")
def spear_stuck():
    fr = frames_of(32, 48, 10)
    for f, c in enumerate(fr):
        wob = [3, -2, 1.5, -1, .5, 0, 0, 0, 0, 0][f]
        c.line(16, 42, 6 + wob, 6, "A", 1, 2)
        c.line(17, 42, 7 + wob, 6, "A", 3, 3)
        if f < 6:
            puff_layer(c, [(16 + s * (3 + f * 1.5), 41, 2 + f * .4) for s in (-1, 1)], "S", dissolve=max(0, (f - 3) / 3), seed=f)
        if f < 2:
            c.put(c.ring(16, 42, 4 + f * 3, 1, .4), "M", thr=0.3, lo=1, hi=4)
    return fr


@_sp("spear_rise", "솟구치는 창", "바닥에서 날카로운 창날이 연달아 솟구침 (오른쪽으로 진행).", (96, 48), 18, (8, 42), hit=3, anchor="feet")
def spear_rise():
    items = [(14 + i * 13, 32 - (i % 2) * 6, 3.6, i * .8, 0) for i in range(6)]
    return spikes(96, 48, 14, ground=42, items=items, style="ice", seed=3011, grow=1, hold=5)


@_sp("spear_rain", "창비", "하늘에서 창이 우수수 떨어져 꽂힘.", (96, 64), 18, (48, 54), hit=3, anchor="area")
def spear_rain():
    return rain(96, 64, 16, ground=54, count=9, kind="icicle", angle=.2, fall=40, fall_frames=3, impact="dust", seed=3012, spread=78, item_size=1.5)


@_sp("spear_wave", "창끝 충격파", "찌른 창끝에서 반달 충격파가 앞으로 퍼져 나감.", (96, 32), 22, (4, 16), hit=3)
def spear_wave():
    fr = thrust(96, 32, 12, y=16, x0=4, x1=46, w=3, seed=3013, ring=False)
    for f, c in enumerate(fr):
        for i in range(3):
            t = f - 2 - i * 2
            if 0 <= t < 7:
                x = 46 + t * 7
                c.put(c.ring(x - 8, 16, 9 + i, 1.4, sy=1.4) * (c.X > x - 4), "M", thr=0.3, lo=min(5, t // 2 + i), hi=5)
    return fr


@_sp("spear_counter", "반격 찌르기", "막는 순간 번쩍 → 곧바로 날카로운 찌르기.", (64, 32), 24, (8, 16), hit=5)
def spear_counter():
    fr = frames_of(64, 32, 13)
    th = thrust(64, 32, 9, y=16, x0=8, x1=58, w=3, seed=3014)
    for f, c in enumerate(fr):
        if f < 4:
            c.put(c.star(10, 16, 10 - f * 2, 10 - f * 2, 1.4, .78), "M", thr=0.15, lo=0, hi=2)
            if f == 1:
                c.icon("exclaim", 10, 4)
        else:
            paste(c, th[f - 4], 0, 0)
    return fr


@_sp("spear_dragon", "용창", "창 주위로 용처럼 꿈틀대는 기운이 감기며 크게 찌름.", (96, 48), 22, (4, 24), hit=4, variants=["fire", "ice", "electric", "holy", "dark"], tags=["shake"])
def spear_dragon():
    th = thrust(96, 48, 12, y=24, x0=4, x1=88, w=4, seed=3015, tip_r=14)
    wh = whip(96, 48, 12, x0=4, y0=24, length=84, waves=2.0, amp=9, snap=False, thick=2, seed=3015)
    return merge(wh, th)


@_sp("spear_lightning", "뇌창", "번개가 창을 따라 지그재그로 뻗는 찌르기.", (96, 32), 24, (4, 16), hit=3, variants=["electric", "holy", "dark", "arcane"])
def spear_lightning():
    fr = thrust(96, 32, 10, y=16, x0=4, x1=90, w=2.8, seed=3016)
    for f, c in enumerate(fr):
        if 1 <= f <= 6:
            rr = np.random.default_rng(3016 + f)
            draw_bolt(c, bolt_points(6, 16, 4 + 86 * min(1, f / 2), 16, 9, 5, rr), core=0, glow=3)
    return fr


@_sp("spear_pierce_line", "관통 섬광", "일직선으로 전부 꿰뚫는 가는 섬광 + 지나간 자리 불꽃 (128px).", (128, 16), 24, (0, 8), hit=2)
def spear_pierce_line():
    fr = frames_of(128, 16, 9)
    r = rng(3017)
    hits = [r.uniform(30, 120) for _ in range(4)]
    for f, c in enumerate(fr):
        ext = min(1, (f + 1) / 2) * 126
        w = [1.5, 2.6, 2.2, 1.6, 1.1, .8, .5, .3, .2][f]
        h, s = c.seg(0, 8, ext, 8, w * .4, w)
        c.put(h, "M", thr=0.1, lo=0, hi=3)
        for x in hits:
            if x < ext and 1 <= f <= 5:
                c.put(c.star(x, 8, 5 - f * .6, 5 - f * .6, 1), "M", thr=0.2, lo=0, hi=2)
    return fr


@_sp("spear_guard", "창 회전 방어 (지속)", "앞에서 창을 빙글빙글 돌려 막는 원판 (반복).", (48, 48), 16, (24, 24), hit=-1, loop=True)
def spear_guard():
    fr = frames_of(48, 48, 6)
    for f, c in enumerate(fr):
        a = TAU * f / 6 * .5
        c.put(c.ring(24, 24, 18, 1.4, sy=1.0), "M", thr=0.3, lo=2, hi=4)
        c.put(c.disc(24, 24, 18) * .35, "M", thr=0.2, lo=4, hi=5, dither=.2, under=True)
        for k in (0, math.pi / 3, -math.pi / 3):
            b = a + k
            c.line(24 - math.cos(b) * 19, 24 - math.sin(b) * 19, 24 + math.cos(b) * 19, 24 + math.sin(b) * 19, "M", 0 if k == 0 else 3, 1 if k == 0 else 4)
    return fr


@_sp("spear_sweep_up", "올려베기", "아래에서 위로 크게 올려치는 호.", (48, 64), 24, (24, 40), hit=2)
def spear_sweep_up():
    return sweep(48, 64, 9, cx=18, cy=36, R=26, a0=1.6, a1=-1.4, sy=1, wmax=6, flip=False, seed=3019)


@_sp("spear_impact", "창 착탄", "창끝이 박히는 순간 뾰족한 섬광 + 오른쪽으로 튀는 불꽃.", (32, 32), 24, (12, 16), hit=0)
def spear_impact():
    fr = frames_of(32, 32, 7)
    r = rng(3020)
    ps = [Particle(12, 16, math.cos(a) * s, math.sin(a) * s, 4, drag=.8) for a, s in [(r.uniform(-.9, .9), r.uniform(2, 3.4)) for _ in range(7)]]
    for f, c in enumerate(fr):
        if f < 3:
            c.put(c.star(12, 16, 12 - f * 3, 4 - f, 1.0), "M", thr=0.15, lo=0, hi=2)
            c.put(c.disc(12, 16, 3 - f), "M", thr=0.05, lo=0, hi=0)
        if f == 2:
            c.put(c.ring(12, 16, 6, 1.2), "M", thr=0.3, lo=2, hi=5)
        for p in ps:
            if p.alive:
                draw_streak(c, p, "M", .9, 1 + int(p.k * 2), 4)
                p.step()
    return fr


# ================================================================== BLUNT
BL = ["steel", "earth", "fire", "electric", "ice"]


def _bl(name, ko, desc, size, fps, pivot, hit=2, anchor="center", variants=BL, loop=False, tags=()):
    return effect(name, "blunt", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_bl("axe_chop", "도끼 내려찍기", "굵고 무거운 초승달로 내려찍는 도끼질.", (64, 64), 22, (32, 32), hit=2)
def axe_chop():
    return sweep(64, 64, 10, R=24, a0=-2.3, a1=1.0, wmax=12, sparks=8, seed=3101)


@_bl("axe_cleave", "대회전 베기", "넓게 가로로 휘두르는 묵직한 베기.", (80, 48), 22, (40, 28), hit=3)
def axe_cleave():
    return sweep(80, 48, 10, cx=40, cy=28, R=34, a0=-3.0, a1=.4, sy=.45, wmax=14, sparks=8, seed=3102)


@_bl("axe_whirlwind", "회오리 도끼 (지속)", "도끼를 들고 빙글빙글 도는 회전 베기 + 먼지 (반복).", (64, 48), 20, (32, 40), hit=-1, anchor="feet", loop=True)
def axe_whirlwind():
    fr = frames_of(64, 48, 8)
    for f, c in enumerate(fr):
        for k in (0, math.pi):
            a = TAU * f / 8 + k
            _crescent(c, 32, 26, 26, a - 2.2, a, 1, 0, 7, .9, sy=.42, inner=False)
        c.put(c.ring(32, 40, 26, 1.2, .3), "M", thr=0.3, lo=3, hi=5)
        puff_layer(c, [(32 + math.cos(TAU * (f / 8 + i / 3)) * 24, 41, 3) for i in range(3)], "S", dissolve=.3, seed=f)
    return fr


@_bl("axe_throw", "투척 도끼", "빙글빙글 돌며 날아가는 도끼 (투사체).", (32, 32), 18, (24, 16), hit=-1, anchor="projectile", loop=True)
def axe_throw():
    return spinner(32, 32, 8, "axe", cx=19, cy=16, size=9, trail=1)


@_bl("axe_split", "쪼개기", "세로로 내리쳐 앞쪽으로 땅이 쩍 갈라짐 (기준점 = 내려친 곳).", (80, 64), 22, (16, 56), hit=2, anchor="feet", tags=["shake"])
def axe_split():
    fr = frames_of(80, 64, 14)
    sw = sweep(48, 64, 6, cx=10, cy=36, R=20, a0=-1.8, a1=1.4, wmax=10, seed=3105)
    r = rng(3105)
    pts = [(16, 56)] + [(16 + i * 6, 56 + r.uniform(-1.5, 1.5)) for i in range(1, 11)]
    for f, c in enumerate(fr):
        if f < 6:
            paste(c, sw[f], 0, 0)
        if f >= 2:
            n = min(len(pts) - 1, (f - 2) * 2 + 1)
            for a, b in zip(pts[:n], pts[1:n + 1]):
                c.line(a[0], a[1], b[0], b[1], "M", 5, 5)
                c.line(a[0], a[1] - 1, b[0], b[1] - 1, "M", 1 if f < 8 else 3, 2)
            if f < 8:
                puff_layer(c, [(16 + (f - 2) * 12, 54, 3)], "S", dissolve=.2, seed=f)
        if f == 2:
            c.put(c.star(16, 56, 14, 5, 1.4), "M", thr=0.15, lo=0, hi=1)
    return fr


@_bl("hammer_smash", "망치 내려치기", "망치를 크게 내려쳐 금이 가고 돌이 튐.", (64, 48), 20, (32, 40), hit=2, anchor="feet", tags=["shake"])
def hammer_smash():
    return smash(64, 48, 13, cx=32, gy=40, power=1.0, seed=3106)


@_bl("hammer_quake", "대지 강타", "엄청난 내려치기 — 넓게 갈라지는 땅 + 큰 충격 링 (96px).", (96, 56), 18, (48, 46), hit=2, anchor="feet", tags=["shake"])
def hammer_quake():
    return smash(96, 56, 15, cx=48, gy=46, power=1.6, cracks=10, rocks=14, seed=3107)


@_bl("hammer_spin", "망치 돌리기", "묵직한 망치로 한 바퀴 크게 휘두름.", (64, 48), 20, (32, 26), hit=3)
def hammer_spin():
    return sweep(64, 48, 11, cx=32, cy=26, R=26, a0=-3.4, a1=2.7, sy=.45, wmax=10, inner=False, seed=3108)


@_bl("hammer_uppercut", "올려치기", "아래에서 위로 쳐올리며 별이 튀어 오름. 띄우기.", (48, 64), 22, (24, 44), hit=3)
def hammer_uppercut():
    fr = sweep(48, 64, 11, cx=18, cy=38, R=24, a0=1.6, a1=-1.3, wmax=11, seed=3109)
    st = [Particle(30, 14, math.cos(a) * 1.4, -2 + math.sin(a), 7, g=.25) for a in (-2.4, -1.6, -.8)]
    for f, c in enumerate(fr):
        if f >= 3:
            for p in st:
                if p.alive:
                    c.icon("star", p.x, p.y, dim=max(0, int(p.k * 4) - 1))
                    p.step()
    return fr


@_bl("hammer_stun", "기절 강타", "꽝! 큰 충격 + 별이 머리 위를 빙빙.", (48, 48), 20, (24, 28), hit=0)
def hammer_stun():
    fr = burst(48, 48, 14, cy=28, flash=7, star=18, star_w=2.6, ring=(8, 20), sparks=8, shape_kind="spiky", spiky_n=8, seed=3110)
    for f, c in enumerate(fr):
        if f >= 4:
            for i in range(3):
                a = TAU * (i / 3 + f / 10)
                c.icon("star", 24 + math.cos(a) * 10, 8 + math.sin(a) * 3, dim=1 if math.sin(a) < 0 else 0)
    return fr


@_bl("mace_bash", "철퇴 타격", "가시 모양 충격 + 두 겹 링. 철퇴·모닝스타.", (48, 48), 22, (24, 24), hit=0)
def mace_bash():
    return burst(48, 48, 9, flash=6, star=20, ring=(9, 21), sparks=10, shape_kind="spiky", spiky_n=10, debris=4, seed=3111)


@_bl("club_bonk", "몽둥이 딱", "만화 같은 '딱!' 별 섬광 + 작은 별. 귀여운 타격.", (32, 32), 20, (16, 16), hit=0, variants=["gold", "steel", "earth", "pink"])
def club_bonk():
    fr = frames_of(32, 32, 9)
    for f, c in enumerate(fr):
        if f < 4:
            c.put(c.spiky(16, 16, 5 - f, 13 - f * 2, 6, .2, sharp=1.2), "M", thr=0.08, lo=0, hi=3)
        if 1 <= f <= 7:
            for i in range(3):
                a = -math.pi / 2 + (i - 1) * .9
                c.icon("star", 16 + math.cos(a) * (6 + f * 1.6), 16 + math.sin(a) * (6 + f * 1.6) + f * f * .1, dim=max(0, f - 5))
    return fr


@_bl("shield_bash", "방패 치기", "방패를 앞으로 들이받는 충격 + 반원 파동.", (48, 48), 22, (16, 24), hit=1)
def shield_bash():
    fr = frames_of(48, 48, 10)
    for f, c in enumerate(fr):
        x = 12 + min(f, 3) * 4
        if f < 6:
            c.icon("shield", x, 24, scale=2, dim=max(0, f - 4))
        for i in range(2):
            t = f - 2 - i * 2
            if 0 <= t < 6:
                c.put(c.ring(x + 6 + t * 4, 24, 6 + t * 2, 1.3, sy=1.8) * (c.X > x + 6 + t * 4), "M", thr=0.3, lo=t // 2, hi=5)
        if f == 3:
            c.put(c.star(x + 10, 24, 6, 12, 1.4), "M", thr=0.15, lo=0, hi=1)
    return fr


@_bl("ground_slam", "지면 강타 파편", "내려친 자리에서 돌 파편이 위로 확 솟구침.", (64, 56), 20, (32, 48), hit=1, anchor="feet", tags=["shake"])
def ground_slam():
    return smash(64, 56, 13, cx=32, gy=48, power=1.1, arc=False, rocks=22, cracks=5, seed=3114)


@_bl("shockwave_line", "직선 충격파", "땅을 타고 앞으로 달려가는 충격 (흙먼지·금) (128px, 기준점 = 시작점).", (128, 32), 20, (4, 26), hit=3, anchor="feet")
def shockwave_line():
    fr = frames_of(128, 32, 14)
    for f, c in enumerate(fr):
        for i in range(10):
            t = f - i * .9
            if 0 <= t < 5:
                x = 8 + i * 12
                c.put(c.ring(x, 26, 3 + t * 1.6, 1.2, .5), "M", thr=0.3, lo=min(5, int(t)), hi=5)
                if t < 3:
                    puff_layer(c, [(x, 23 - t, 2 + t)], "S", dissolve=t / 3, seed=i + f)
                if t < 1:
                    c.line(x - 4, 26, x + 4, 25, "M", 1, 2)
    return fr


@_bl("axe_rage", "광폭 연속 베기", "도끼를 좌우로 세 번 미친 듯이 휘두름.", (64, 64), 26, (32, 32), hit=2)
def axe_rage():
    a = sweep(64, 64, 9, R=24, a0=-2.4, a1=.8, wmax=10, seed=3116)
    b = delay(sweep(64, 64, 9, R=22, a0=-.6, a1=2.6, wmax=9, flip=True, seed=3117), 3)
    c3 = delay(sweep(64, 64, 9, R=26, a0=-2.0, a1=1.2, wmax=11, sparks=8, seed=3118), 6)
    return merge(a, b, c3)


@_bl("hammer_thunder", "뇌신의 망치", "번개가 망치와 함께 내리꽂히며 땅이 터짐.", (48, 80), 20, (24, 72), hit=2, anchor="feet", variants=["electric", "holy", "steel", "arcane"], tags=["shake"])
def hammer_thunder():
    sm = smash(48, 80, 12, cx=24, gy=72, power=.9, arc=False, seed=3119)
    fr = frames_of(48, 80, 14)
    for f, c in enumerate(fr):
        if f < 5:
            rr = np.random.default_rng(3119 + f)
            draw_bolt(c, bolt_points(24 + rr.uniform(-4, 4), 0, 24, 72, 9, 6, rr), core=0, glow=3)
        stamp(c, sm, 24, 72, f - 1, (24, 72))
    return fr


@_bl("axe_execute", "처형", "하늘에서 거대한 칼날이 세로로 떨어지며 붉은 섬광 (치명타 마무리).", (64, 80), 20, (32, 72), hit=3, anchor="feet",
     variants=["blood", "steel", "dark", "fire"], tags=["shake"])
def axe_execute():
    sw = sweep(64, 80, 8, cx=6, cy=40, R=34, a0=-1.5, a1=1.3, wmax=14, seed=3120)
    sm = smash(64, 80, 12, cx=32, gy=72, power=1.1, arc=False, seed=3120)
    fr = frames_of(64, 80, 16)
    for f, c in enumerate(fr):
        if f < 8:
            paste(c, sw[f], 0, 0)
        stamp(c, sm, 32, 72, f - 3, (32, 72))
        if f == 3:
            c.put(c.disc(32, 50, 30, 1.4), "M", thr=0.04, lo=0, hi=1)
    return fr


@_bl("heavy_impact", "둔기 착탄", "묵직하게 짓눌리는 타격 — 납작한 섬광 + 두꺼운 링.", (48, 32), 22, (24, 18), hit=0)
def heavy_impact():
    fr = frames_of(48, 32, 8)
    for f, c in enumerate(fr):
        if f < 3:
            c.put(c.disc(24, 18, 9 - f * 2, .6), "M", thr=0.05, lo=0, hi=2)
            c.put(c.star(24, 18, 18 - f * 3, 7 - f, 1.8), "M", thr=0.15, lo=0, hi=3)
        if 1 <= f <= 6:
            c.put(c.ring(24, 18, 6 + f * 3, 2.4 - f * .3, .6), "M", thr=0.3, lo=f // 2, hi=5)
    return fr


@_bl("weapon_break", "무기 파괴", "쨍그랑! 금속 조각이 사방으로 튀고 반짝. 무기·방어구 파괴.", (48, 48), 20, (24, 24), hit=0, variants=["steel", "gold", "ice"])
def weapon_break():
    r = rng(3122)
    sh = [Particle(24, 24, math.cos(a) * s, math.sin(a) * s - 1, 10, g=.3, size=int(r.integers(1, 3))) for a, s in [(r.uniform(0, TAU), r.uniform(1.4, 3)) for _ in range(12)]]
    fr = frames_of(48, 48, 12)
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.star(24, 24, 12, 12, 1.5, .4), "M", thr=0.15, lo=0, hi=1)
        for p in sh:
            if p.alive:
                c.line(p.x, p.y, p.x + p.vx * .6, p.y + p.vy * .6, "M", 1 + int(p.k * 3), 2 + int(p.k * 3))
                p.step()
        if f in (3, 6):
            c.sparkle(r.uniform(10, 38), r.uniform(10, 38), 2, "M", 0)
    return fr


# ================================================================== DAGGER
DG = ["steel", "dark", "poison", "blood", "gold"]


def _dg(name, ko, desc, size, fps, pivot, hit=1, anchor="center", variants=DG, loop=False, tags=()):
    return effect(name, "dagger", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_dg("dagger_stab", "단검 찌르기", "짧고 빠른 찌르기.", (48, 24), 28, (4, 12))
def dagger_stab():
    return thrust(48, 24, 7, y=12, x0=4, x1=42, w=2.0, seed=3201, tip_r=6)


@_dg("dagger_flurry", "연속 찌르기", "다섯 번 쉴 새 없이 찌름.", (48, 32), 30, (4, 16))
def dagger_flurry():
    return thrust(48, 32, 11, y=16, x0=4, x1=42, w=1.8, count=5, gap=1, ys=[16, 10, 22, 13, 19], seed=3202, tip_r=6, lines=False)


@_dg("dagger_slash", "단검 베기", "작고 날렵한 초승달 베기.", (48, 48), 28, (24, 24))
def dagger_slash():
    return sweep(48, 48, 8, R=16, a0=-2.4, a1=.7, wmax=5, sparks=4, seed=3203)


@_dg("dagger_x", "교차 베기", "두 단검으로 X자를 그음.", (48, 48), 28, (24, 24), hit=2)
def dagger_x():
    a = sweep(48, 48, 8, R=17, a0=-2.4, a1=.6, wmax=5, seed=3204)
    b = delay(sweep(48, 48, 8, R=17, a0=-.7, a1=2.5, wmax=5, flip=True, seed=3205), 2)
    return merge(a, b)


@_dg("backstab", "기습", "그림자에서 튀어나와 세로로 벤 뒤 붉게 번쩍 (치명타).", (48, 48), 24, (24, 24), hit=3, variants=["blood", "dark", "steel", "poison"])
def backstab():
    fr = frames_of(48, 48, 12)
    sl = sweep(48, 48, 8, cx=14, cy=24, R=18, a0=-1.4, a1=1.4, wmax=6, seed=3206)
    for f, c in enumerate(fr):
        if f < 3:
            puff_layer(c, [(16, 30, 4 + f * 2), (24, 32, 3 + f)], "S", dissolve=f / 3, seed=f)
        if 2 <= f < 10:
            paste(c, sl[f - 2], 0, 0)
        if f == 4:
            c.put(c.star(24, 24, 16, 16, 1.6, .78), "M", thr=0.15, lo=0, hi=1)
            c.icon("exclaim", 36, 8)
    return fr


@_dg("assassinate", "암살", "화면이 어두워지듯 한 줄 섬광 → 잠깐 정적 → 붉은 폭발.", (64, 64), 22, (32, 32), hit=6, variants=["blood", "dark", "steel"], tags=["shake"])
def assassinate():
    fr = frames_of(64, 64, 14)
    bb = burst(64, 64, 8, flash=8, star=24, ring=(10, 26), sparks=12, shape_kind="spiky", spiky_n=14, seed=3207)
    for f, c in enumerate(fr):
        if f < 3:
            h, s = c.seg(6, 58, 58, 6, .4, [1.2, 2.2, 1.6][f])
            c.put(h, "M", thr=0.1, lo=0, hi=2)
        elif f < 6:
            h, s = c.seg(6, 58, 58, 6, .2, .7)
            c.put(h, "M", thr=0.2, lo=3, hi=4)
        else:
            paste(c, bb[f - 6], 0, 0)
    return fr


@_dg("shadow_strike", "그림자 습격", "왼쪽에서 연기로 사라져 → 검은 궤적 → 오른쪽에서 벰.", (80, 48), 24, (8, 30), hit=5, variants=["dark", "blood", "smoke"])
def shadow_strike():
    fr = frames_of(80, 48, 13)
    sl = sweep(48, 48, 8, R=17, a0=-2.4, a1=.7, wmax=6, seed=3208)
    for f, c in enumerate(fr):
        if f < 5:
            puff_layer(c, [(8, 30 - f, 4 + f * 1.5)], "S", dissolve=f / 5, seed=f)
        if 1 <= f <= 5:
            c.line(10, 30, 10 + f * 11, 26 - f, "M", 4, 2)
            c.line(10, 32, 10 + f * 11, 28 - f, "M", 5, 3)
        if f >= 4:
            stamp(c, sl, 58, 24, f - 4, (24, 24))
    return fr


@_dg("poison_blade", "독 칼날", "독이 묻은 칼날 베기 + 초록 방울이 뚝뚝.", (48, 48), 26, (24, 24), variants=["poison", "nature", "dark"])
def poison_blade():
    fr = sweep(48, 48, 11, R=17, a0=-2.4, a1=.7, wmax=6, seed=3209)
    r = rng(3209)
    dr = []
    for f, c in enumerate(fr):
        if f in (2, 3, 4):
            for _ in range(2):
                a = r.uniform(-2.2, .6)
                dr.append(Particle(24 + math.cos(a) * 17, 24 + math.sin(a) * 17, 0, r.uniform(.2, .8), 8, g=.25))
        for p in dr:
            if p.alive:
                shape(c, "bubble" if p.k < .3 else "dot2", p.x, p.y, p.k, "M", 1)
                p.step()
    return fr


@_dg("bleed_cut", "출혈 베기", "날카로운 베기 + 붉은 방울이 튐 (출혈 부여).", (48, 48), 26, (24, 24), variants=["blood", "dark", "fire"])
def bleed_cut():
    fr = sweep(48, 48, 10, R=17, a0=-2.4, a1=.7, wmax=6, sparks=0, seed=3210)
    r = rng(3210)
    dr = []
    for f, c in enumerate(fr):
        if f == 3:
            for _ in range(7):
                a = r.uniform(-1, 1)
                dr.append(Particle(36, 30, math.cos(a) * r.uniform(1, 2.4), math.sin(a) * 1.4 - 1, 7, g=.3))
        for p in dr:
            if p.alive:
                c.icon("drop", p.x, p.y, dim=int(p.k * 2)) if p.k < .3 else c.dot(p.x, p.y, "M", 2 + int(p.k * 3), 2)
                p.step()
    return fr


@_dg("dagger_dance", "칼춤", "여기저기서 작은 베기가 번개처럼 연달아 번쩍임.", (64, 48), 28, (32, 24), hit=2)
def dagger_dance():
    r = rng(3211)
    subs = [(r.uniform(16, 48), r.uniform(12, 36), i * 1.2, r.uniform(-1, 1)) for i in range(7)]
    fr = frames_of(64, 48, 16)
    for (x, y, d, rot) in subs:
        s = sweep(32, 32, 6, R=10, a0=-2.4 + rot, a1=.6 + rot, wmax=4, crumble=False, seed=int(x * 10))
        for f, c in enumerate(fr):
            stamp(c, s, x, y, int(f - d), (16, 16))
    return fr


@_dg("kunai_throw", "쿠나이", "날아가는 쿠나이 + 고리 장식 + 바람 줄 (투사체).", (32, 16), 18, (29, 8), hit=-1, anchor="projectile", loop=True)
def kunai_throw():
    fr = frames_of(32, 16, 6)
    for f, c in enumerate(fr):
        shaded(c, poly(c, [(18, 7), (24, 6), (30, 8), (24, 10), (18, 9)]), lo=0, hi=5)
        c.line(12, 8, 18, 8, "A", 2, 3)
        c.put(c.ring(10, 8, 1.8, .8), "A", thr=0.2, lo=1, hi=3)
        for i in range(2):
            x = 8 - ((i * 4 + f * 2) % 8)
            c.line(x, 5 + i * 6, x + 4, 5 + i * 6, "M", 3, 4)
    return fr


@_dg("dagger_spin", "단검 회전 투척", "빙글빙글 돌며 날아가는 단검 (투사체).", (32, 32), 20, (24, 16), hit=-1, anchor="projectile", loop=True)
def dagger_spin():
    return spinner(32, 32, 8, "dagger", cx=19, cy=16, size=8, trail=1)


@_dg("fan_of_knives", "부채 칼날", "손에서 작은 칼날 다섯 개가 부채꼴로 날아감 (기준점 = 손).", (64, 48), 24, (6, 24), hit=3)
def fan_of_knives():
    fr = frames_of(64, 48, 9)
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.disc(6, 24, 4 - f), "M", thr=0.05, lo=0, hi=1)
        for a in (-.5, -.25, 0, .25, .5):
            d = 4 + f * 7
            x = 6 + math.cos(a) * d; y = 24 + math.sin(a) * d
            if x < 62:
                shaded(c, poly(c, rot_pts([(-4, -1), (2, -1.2), (5, 0), (2, 1.2), (-4, 1)], x, y, a)), lo=0, hi=5)
                c.line(x - math.cos(a) * 9, y - math.sin(a) * 9, x - math.cos(a) * 5, y - math.sin(a) * 5, "M", 4, 3)
    return fr


@_dg("smoke_bomb", "연막탄", "펑! 짙은 연기가 크게 퍼짐. 도주·은신.", (64, 48), 16, (32, 40), hit=0, anchor="feet", variants=["smoke", "dark", "pink", "poison"])
def smoke_bomb():
    return puffs(64, 48, 16, cx=32, cy=32, count=10, spread=20, rise=.6, r0=4, r1=11, seed=3214, flash=True, ring=True)


@_dg("assassin_mark", "암살 표식 (지속)", "머리 위 단검 표식이 빨갛게 깜빡 (반복). 표적 지정.", (32, 32), 8, (16, 26), hit=-1, anchor="head", loop=True, variants=["blood", "dark", "gold"])
def assassin_mark():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        c.icon("dagger", 16, 13 + (1 if f % 4 == 0 else 0), flip=False)
        c.put(c.ring(16, 13, 9 + (f % 4) * .4, 1.0), "M", thr=0.3, lo=1 if f < 4 else 3, hi=4)
    return fr


@_dg("crit_slash", "치명 일격", "커다란 X 섬광 + 사방 불꽃. 치명타.", (48, 48), 24, (24, 24), hit=1, variants=["blood", "gold", "steel", "dark"])
def crit_slash():
    fr = frames_of(48, 48, 9)
    r = rng(3216)
    ps = []
    for f, c in enumerate(fr):
        w = [1.5, 3, 3.4, 2.6, 1.8, 1.1, .7, .4, .2][f]
        for (x0, y0, x1, y1) in ((6, 6, 42, 42), (42, 6, 6, 42)):
            h, s = c.seg(x0, y0, x1, y1, w * .3, w)
            h2, _ = c.seg(x1, y1, x0, y0, w * .3, w)
            c.put(np.maximum(h, h2), "M", thr=0.12, lo=min(3, f // 2), hi=min(5, 3 + f // 3))
        if f == 1:
            for _ in range(10):
                a = r.uniform(0, TAU)
                ps.append(Particle(24, 24, math.cos(a) * 3, math.sin(a) * 3, 5, drag=.8))
        for p in ps:
            if p.alive:
                draw_streak(c, p, "M", .9, 1, 4)
                p.step()
    return fr


@_dg("twin_fang", "쌍아", "평행한 두 줄 베기가 동시에 번뜩.", (48, 48), 28, (24, 24))
def twin_fang():
    a = sweep(48, 48, 8, cx=22, cy=22, R=16, a0=-2.4, a1=.7, wmax=4, seed=3217)
    b = sweep(48, 48, 8, cx=26, cy=28, R=16, a0=-2.4, a1=.7, wmax=4, seed=3218)
    return merge(a, b)


@_dg("dagger_impact", "단검 착탄", "작고 뾰족한 섬광. 단검·바늘 명중.", (24, 24), 26, (12, 12), hit=0)
def dagger_impact():
    fr = frames_of(24, 24, 6)
    for f, c in enumerate(fr):
        if f < 3:
            c.put(c.star(12, 12, 8 - f * 2, 8 - f * 2, .9, .78), "M", thr=0.15, lo=0, hi=2)
        if 1 <= f <= 4:
            c.put(c.ring(12, 12, 3 + f * 1.6, .8), "M", thr=0.3, lo=f, hi=5)
    return fr


@_dg("shadow_clone", "분신술", "펑 연기 + 양옆에 그림자 분신 실루엣이 나타남.", (64, 48), 16, (32, 44), hit=3, anchor="feet", variants=["dark", "smoke", "arcane"])
def shadow_clone():
    from kit import rrect_ring
    sm = puffs(64, 48, 12, cx=32, cy=34, count=8, spread=22, rise=.4, r0=3, r1=7, seed=3219, flash=True)
    for f, c in enumerate(sm):
        if f >= 3:
            for x in (14, 50):
                d = max(0, f - 9)
                c.put(np.maximum(rrect_ring(c, x, 32, 10, 24, 5, 1), c.ring(x, 16, 4, 1)), "M", thr=0.3, lo=min(5, 2 + d), hi=5)
                c.put(np.where((np.abs(c.X - x) < 4) & (c.Y > 22) & (c.Y < 42) & ((c.X.astype(int) + c.Y.astype(int)) % 2 == 0), .5, 0), "M", thr=0.2, lo=min(5, 3 + d), hi=5, under=True)
    return sm


@_dg("venom_mark", "맹독 표식 (지속)", "머리 위 초록 독방울이 꿀렁꿀렁 (반복). 독 중첩 표시.", (16, 24), 8, (8, 20), hit=-1, anchor="head", loop=True, variants=["poison", "nature", "dark"])
def venom_mark():
    fr = frames_of(16, 24, 8)
    for f, c in enumerate(fr):
        c.icon("drop", 8, 10 + (1 if f in (3, 4) else 0), scale=2)
        if f == 5:
            c.dot(8, 19, "M", 2)
    return fr


# ================================================================== FIST
FS = ["steel", "fire", "gold", "electric", "wind"]


def _fs(name, ko, desc, size, fps, pivot, hit=0, anchor="center", variants=FS, loop=False, tags=()):
    return effect(name, "fist", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_fs("jab", "잽", "작고 빠른 주먹 타격 섬광 + 짧은 선.", (32, 32), 28, (16, 16))
def jab():
    fr = frames_of(32, 32, 6)
    for f, c in enumerate(fr):
        if f < 3:
            c.put(c.spiky(16, 16, 3, 9 - f * 2, 6, .1), "M", thr=0.08, lo=0, hi=2)
        if f < 4:
            for k in (-4, 0, 4):
                c.line(2, 16 + k, 9 - f, 16 + k, "M", 3, 2)
        if f == 2:
            c.put(c.ring(16, 16, 7, 1), "M", thr=0.3, lo=2, hi=5)
    return fr


@_fs("straight", "정권", "주먹 아이콘이 쭉 뻗어 나가며 충격 링.", (48, 32), 24, (8, 16), hit=2)
def straight():
    fr = frames_of(48, 32, 9)
    for f, c in enumerate(fr):
        x = 10 + min(f, 2) * 12
        if f < 6:
            c.icon("fist", x, 16, scale=2, dim=max(0, f - 4))
            for k in (-5, 0, 5):
                c.line(2, 16 + k, x - 8, 16 + k, "M", 4, 2)
        if 2 <= f <= 6:
            c.put(c.ring(x + 8, 16, 3 + (f - 2) * 3, 1.3, sy=1.6), "M", thr=0.3, lo=f - 2, hi=5)
        if f == 2:
            c.put(c.star(x + 8, 16, 8, 8, 1.3), "M", thr=0.15, lo=0, hi=1)
    return fr


@_fs("uppercut", "어퍼컷", "아래서 위로 치솟는 호 + 위로 튀는 별.", (32, 48), 26, (16, 34), hit=2)
def uppercut():
    fr = sweep(32, 48, 9, cx=8, cy=30, R=18, a0=1.4, a1=-1.4, wmax=5, seed=3301)
    for f, c in enumerate(fr):
        if 2 <= f <= 7:
            c.icon("star", 22, 10 - (f - 2) * 1.4, dim=max(0, f - 5))
    return fr


@_fs("hook", "훅", "옆에서 휘어 들어오는 주먹 궤적 + 타격.", (48, 48), 26, (24, 24), hit=2)
def hook():
    sw = sweep(48, 48, 6, cx=20, cy=28, R=16, a0=2.6, a1=-.2, sy=.6, wmax=5, seed=3302, crumble=False)
    im = delay(impact_star(48, 48, 6, cx=36, cy=24, size=9, seed=3302), 2)
    return merge(sw, im)


@_fs("kick", "발차기", "아래에서 위로 휘두르는 발 궤적 + 타격.", (48, 48), 24, (24, 30), hit=2)
def kick():
    sw = sweep(48, 48, 7, cx=16, cy=34, R=20, a0=1.8, a1=-.6, wmax=6, seed=3303, crumble=False)
    im = delay(impact_star(48, 48, 6, cx=34, cy=18, size=9, seed=3303), 2)
    return merge(sw, im)


@_fs("roundhouse", "돌려차기", "옆으로 크게 도는 발 궤적 + 묵직한 타격.", (64, 48), 24, (32, 26), hit=3)
def roundhouse():
    sw = sweep(64, 48, 8, cx=32, cy=26, R=24, a0=-3.0, a1=.2, sy=.5, wmax=7, seed=3304, crumble=False)
    im = delay(impact_star(64, 48, 7, cx=56, cy=26, size=11, seed=3304), 3)
    return merge(sw, im)


@_fs("combo_punch", "연타", "주먹 타격이 여섯 번 다닥다닥.", (48, 48), 30, (24, 24), hit=1)
def combo_punch():
    r = rng(3305)
    fr = frames_of(48, 48, 14)
    for i in range(6):
        im = impact_star(32, 32, 5, size=10, sparks=4, ring=True, seed=3305 + i)
        x, y = 24 + r.uniform(-9, 9), 24 + r.uniform(-9, 9)
        for f, c in enumerate(fr):
            stamp(c, im, x, y, f - i * 1.5, (16, 16))
    return fr


@_fs("hundred_fists", "백열권", "수많은 주먹 잔상이 앞으로 쏟아짐.", (64, 48), 30, (6, 24), hit=2)
def hundred_fists():
    r = rng(3306)
    hits = [(r.uniform(10, 40), r.uniform(-14, 14), r.uniform(0, 10)) for _ in range(14)]
    fr = frames_of(64, 48, 14)
    for f, c in enumerate(fr):
        for (ln, dy, t0) in hits:
            t = f - t0
            if 0 <= t < 3:
                x1 = 20 + ln
                c.line(6, 24 + dy * .3, x1, 24 + dy, "M", 4 - t, 2)
                c.icon("fist", x1, 24 + dy, dim=t)
        if f % 2 == 0:
            c.put(c.spiky(58, 24 + r.uniform(-8, 8), 2, 6, 6), "M", thr=0.1, lo=0, hi=2)
    return fr


@_fs("ki_blast", "기공탄", "손에서 쏜 기의 구슬 + 빛 꼬리 (투사체).", (32, 16), 16, (25, 8), hit=-1, anchor="projectile", loop=True,
     variants=["holy", "electric", "fire", "arcane", "heal"])
def ki_blast():
    return projectile(32, 16, 6, head="orb", trail="glow", seed=3307, head_r=4.2)


@_fs("ki_wave", "장풍", "손바닥에서 굵은 기의 파동이 앞으로 뿜어짐 (기준점 = 손).", (96, 32), 20, (4, 16), hit=2, variants=["holy", "electric", "fire", "arcane", "heal"])
def ki_wave():
    return beam(96, 32, 12, y=16, x0=4, w=6.5, kind="plain", seed=3308)


@_fs("ki_charge", "기 모으기 (지속)", "몸 주위로 기운이 솟구치고 바깥에서 빛 선이 빨려 듦 (반복).", (48, 64), 14, (24, 58), hit=-1, anchor="feet", loop=True,
     variants=["holy", "electric", "fire", "arcane", "heal"])
def ki_charge():
    nz = Noise(3309, 48, 8)
    fr = frames_of(48, 64, 8)
    r = rng(3309)
    ls = [(r.uniform(0, TAU), r.random()) for _ in range(8)]
    for f, c in enumerate(fr):
        fl = flame_field(c, 10, 38, 58, 44, f, 8, nz)
        c.put(fl * (np.abs(c.X - 24) > 4), "M", thr=0.32, lo=0, hi=4)
        for (a, p0) in ls:
            p = (p0 + f / 8) % 1
            d = 30 * (1 - p) + 8
            c.line(24 + math.cos(a) * d, 34 + math.sin(a) * d, 24 + math.cos(a) * (d + 5), 34 + math.sin(a) * (d + 5), "M", 1, 3)
        c.put(c.ring(24, 58, 14, 1.2, .3), "M", thr=0.3, lo=1, hi=3)
    return fr


@_fs("palm_strike", "장타", "손바닥 충격이 동심원 파동으로 앞으로 퍼짐.", (48, 48), 22, (12, 24), hit=1)
def palm_strike():
    fr = frames_of(48, 48, 9)
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.disc(14, 24, 6 - f * 2), "M", thr=0.05, lo=0, hi=1)
        for i in range(3):
            t = f - i
            if 0 <= t < 6:
                c.put(c.ring(14 + t * 4, 24, 5 + t * 3, 1.4, sy=1.5) * (c.X > 14 + t * 4 - 2), "M", thr=0.3, lo=t // 2, hi=5)
    return fr


@_fs("dropkick", "드롭킥", "비스듬히 날아들어 꽂히는 발차기 + 큰 충격.", (64, 48), 24, (48, 34), hit=3)
def dropkick():
    fr = frames_of(64, 48, 11)
    im = impact_star(48, 48, 8, size=14, sparks=8, seed=3311)
    for f, c in enumerate(fr):
        if f < 4:
            for k in (-3, 0, 3):
                c.line(4 + k, 6 + k, 4 + f * 12 + k, 6 + f * 8 + k, "M", 4, 2)
        stamp(c, im, 48, 34, f - 3, (24, 24))
    return fr


@_fs("elbow", "팔꿈치 치기", "짧고 날카로운 삼각 섬광.", (32, 32), 26, (16, 16), hit=0)
def elbow():
    fr = frames_of(32, 32, 7)
    for f, c in enumerate(fr):
        if f < 3:
            s = 10 - f * 2.5
            c.put(poly(c, [(16 - s, 16 - s * .8), (16 + s * 1.2, 16), (16 - s, 16 + s * .8)]), "M", thr=0.5, lo=f, hi=f + 1)
        if 1 <= f <= 5:
            c.put(c.ring(16, 16, 4 + f * 2, 1), "M", thr=0.3, lo=f, hi=5)
    return fr


@_fs("ground_pound", "지면 내려치기", "주먹으로 땅을 쾅 내려쳐 먼지 링 + 작은 돌.", (64, 40), 22, (32, 32), hit=1, anchor="feet", tags=["shake"])
def ground_pound():
    return smash(64, 40, 11, cx=32, gy=32, power=.8, arc=False, rocks=6, cracks=5, seed=3313)


@_fs("counter_punch", "카운터", "막는 순간 번쩍 + '!' → 강한 반격 타격.", (48, 48), 24, (24, 24), hit=4)
def counter_punch():
    fr = frames_of(48, 48, 12)
    im = impact_star(48, 48, 8, cx=30, cy=24, size=13, sparks=8, seed=3314)
    for f, c in enumerate(fr):
        if f < 4:
            c.put(c.star(16, 24, 9 - f * 2, 9 - f * 2, 1.3, .78), "M", thr=0.15, lo=0, hi=2)
            c.icon("exclaim", 16, 8)
        stamp(c, im, 30, 24, f - 4, (30, 24))
    return fr


@_fs("spin_kick", "회전 돌려차기", "몸을 돌려 주변을 쓸어 차는 원형 궤적.", (64, 48), 24, (32, 30), hit=3)
def spin_kick():
    return sweep(64, 48, 10, cx=32, cy=30, R=24, a0=-3.4, a1=2.6, sy=.42, wmax=6, inner=False, seed=3315)


@_fs("grab_throw", "잡아 던지기", "머리 위로 넘기는 점선 호 + 반대편 착지 먼지·충격.", (80, 56), 20, (16, 48), hit=8, anchor="feet", tags=["shake"])
def grab_throw():
    fr = frames_of(80, 56, 14)
    sm = smash(48, 40, 10, power=.6, arc=False, seed=3316)
    for f, c in enumerate(fr):
        k = min(1, f / 7)
        for i in range(16):
            t = i / 15
            if t <= k:
                a = math.pi * (1 - t)
                c.dot(40 + math.cos(a) * 26, 48 - math.sin(a) * 30, "M", 1 if t > k - .15 else 3, 2)
        stamp(c, sm, 66, 48, f - 7, (24, 32))
    return fr


@_fs("knuckle_impact", "주먹 착탄", "주먹 아이콘이 퐁 커졌다 사라지며 링. 귀여운 타격.", (32, 32), 22, (16, 16), hit=0, variants=["gold", "steel", "fire", "pink"])
def knuckle_impact():
    fr = frames_of(32, 32, 7)
    for f, c in enumerate(fr):
        if f < 4:
            c.icon("fist", 16, 16, scale=2 if f < 2 else 1, dim=max(0, f - 2))
        if 1 <= f <= 5:
            c.put(c.ring(16, 16, 6 + f * 2, 1.1), "M", thr=0.3, lo=f, hi=5)
    return fr


@_fs("fury_aura", "투기 (지속)", "몸에서 하얗게 타오르는 투기 + 들썩이는 돌 조각 (반복). 격투가 각성.", (32, 48), 14, (16, 43), hit=-1, anchor="feet", loop=True,
     variants=["holy", "fire", "electric", "dark", "heal"])
def fury_aura():
    nz = Noise(3318, 32, 8)
    fr = frames_of(32, 48, 8)
    for f, c in enumerate(fr):
        c.put(flame_field(c, 3, 29, 43, 38, f, 8, nz) * (np.abs(c.X - 16) > 5), "M", thr=0.3, lo=0, hi=4)
        for i, x in enumerate((6, 26)):
            c.dot(x, 40 - ((f * 2 + i * 5) % 10), "M", 4, 2)
    return fr


# ================================================================== STAFF
ST = ["arcane", "holy", "fire", "ice", "nature", "mana"]


def _st(name, ko, desc, size, fps, pivot, hit=1, anchor="center", variants=ST, loop=False, tags=()):
    return effect(name, "staff", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_st("staff_swing", "지팡이 휘두르기", "지팡이 궤적 뒤로 반짝이가 흩날림.", (48, 48), 24, (24, 24), hit=2)
def staff_swing():
    return sweep(48, 48, 10, R=19, a0=-2.4, a1=.7, wmax=4, sparks=6, spark_kind="star", seed=3401)


@_st("staff_slam", "지팡이 내려찍기", "지팡이로 바닥을 찍자 마력 링이 퍼짐.", (64, 40), 22, (32, 32), hit=1, anchor="feet")
def staff_slam():
    fr = nova(64, 40, 10, cx=32, cy=32, r_max=28, sy=.35, th=2.2, p_kind="star", particles=10, seed=3402)
    for f, c in enumerate(fr):
        if f < 3:
            c.line(32, 2 + f * 8, 32, 30, "A", 1, 2)
    return fr


@_st("wand_bolt", "마력탄", "작은 마력 구슬 + 반짝 꼬리 (투사체).", (32, 16), 16, (26, 8), hit=-1, anchor="projectile", loop=True)
def wand_bolt():
    return projectile(32, 16, 6, head="orb", trail="sparkle", seed=3403, head_r=3.0)


@_st("wand_flick", "완드 휘두름", "작은 호 + 별 세 개가 톡톡. 가벼운 마법.", (32, 32), 22, (16, 16), hit=1)
def wand_flick():
    fr = sweep(32, 32, 8, R=11, a0=-2.4, a1=.4, wmax=3, crumble=False, seed=3404)
    for f, c in enumerate(fr):
        for i in range(3):
            t = f - 2 - i
            if 0 <= t < 4:
                c.sparkle(20 + i * 4, 8 + i * 3 - t, [2, 1, 1, 0][t], "M", t)
    return fr


@_st("magic_missile", "매직 미사일", "뾰족한 마력 화살 + 빛 꼬리 (투사체).", (32, 16), 16, (28, 8), hit=-1, anchor="projectile", loop=True)
def magic_missile():
    return projectile(32, 16, 6, head="shard", trail="glow", seed=3405, head_r=3.4)


@_st("staff_orb", "지팡이 끝 구슬 (지속)", "지팡이 끝에서 빛 구슬이 맥동 (반복). 무기 장착 표시.", (32, 32), 10, (16, 16), hit=-1, loop=True)
def staff_orb():
    return orb_loop(32, 32, 8, r=4.5, kind="plus", seed=3406)


@_st("staff_charge", "지팡이 충전 (지속)", "세운 지팡이를 따라 빛이 차오르고 끝에서 입자가 모임 (반복).", (32, 64), 12, (16, 58), hit=-1, anchor="feet", loop=True)
def staff_charge():
    fr = frames_of(32, 64, 8)
    for f, c in enumerate(fr):
        c.line(16, 58, 16, 10, "A", 2, 1)
        y = 58 - ((f * 6) % 48)
        c.put(c.disc(16, y, 2.4), "M", thr=0.1, lo=0, hi=2)
        orb = orb_loop(32, 32, 8, cx=16, cy=10, r=3.5, kind="star", seed=3407, rings=False)[f]
        paste(c, orb, 0, 0)
    return fr


@_st("staff_beam", "지팡이 광선", "지팡이 끝에서 오른쪽으로 마력 광선 (128px).", (128, 24), 18, (2, 12), hit=2)
def staff_beam():
    return beam(128, 24, 10, y=12, x0=2, w=3.6, kind="arcane", seed=3408)


@_st("staff_nova", "마력 파동", "지팡이를 중심으로 마력 고리가 퍼지며 별가루.", (64, 32), 20, (32, 24), hit=1, anchor="feet")
def staff_nova():
    return nova(64, 32, 10, cx=32, cy=24, r_max=30, sy=.38, th=2.4, p_kind="star", particles=14, seed=3409)


@_st("homing_orbs", "유도 구슬 (지속)", "몸 주위를 도는 작은 마력 구슬 넷 (반복). 하나씩 쏘아 보내기.", (48, 32), 12, (24, 16), hit=-1, loop=True)
def homing_orbs():
    fr = frames_of(48, 32, 8)
    for f, c in enumerate(fr):
        items = []
        for i in range(4):
            a = TAU * (i / 4 + f / 8)
            items.append((math.sin(a), a))
        for depth, a in sorted(items):
            x = 24 + math.cos(a) * 17; y = 16 + math.sin(a) * 7
            for k in range(1, 4):
                b = a - k * .18
                c.dot(24 + math.cos(b) * 17, 16 + math.sin(b) * 7, "M", 2 + k)
            c.put(c.disc(x, y, 3.2 if depth > 0 else 2.6), "M", thr=0.08, lo=0 if depth > 0 else 1, hi=3 if depth > 0 else 4)
    return fr


@_st("arcane_barrage", "마력 연사", "작은 마력탄 여섯 발이 줄지어 날아감 (96px, 기준점 = 손).", (96, 32), 24, (4, 16), hit=4)
def arcane_barrage():
    r = rng(3411)
    sh = [(i * 1.5, r.uniform(-6, 6)) for i in range(6)]
    fr = frames_of(96, 32, 14)
    for f, c in enumerate(fr):
        for (t0, dy) in sh:
            t = f - t0
            if 0 <= t < 6:
                x = 6 + t * 16
                c.put(c.disc(x, 16 + dy, 3.2), "M", thr=0.08, lo=0, hi=3)
                c.line(x - 10, 16 + dy, x - 3, 16 + dy, "M", 4, 1)
                c.line(x - 8, 17 + dy, x - 3, 17 + dy, "M", 5, 3)
                if t == 5:
                    c.put(c.ring(x, 16 + dy, 4, 1), "M", thr=0.3, lo=1, hi=4)
        if f < 9 and f % 1.5 < 1:
            c.put(c.disc(4, 16, 3), "M", thr=0.05, lo=0, hi=2)
    return fr


@_st("staff_twirl", "지팡이 회전 (지속)", "지팡이를 빙글빙글 돌리며 반짝이 원 (반복).", (48, 48), 16, (24, 24), hit=-1, loop=True)
def staff_twirl():
    fr = frames_of(48, 48, 8)
    for f, c in enumerate(fr):
        a = TAU * f / 8 * .5
        c.put(c.ring(24, 24, 18, 1.0) * .7, "M", thr=0.35, lo=3, hi=5)
        c.line(24 - math.cos(a) * 18, 24 - math.sin(a) * 18, 24 + math.cos(a) * 18, 24 + math.sin(a) * 18, "A", 1, 2)
        c.put(c.disc(24 + math.cos(a) * 18, 24 + math.sin(a) * 18, 2.6), "M", thr=0.1, lo=0, hi=2)
        c.sparkle(24 - math.cos(a + .6) * 18, 24 - math.sin(a + .6) * 18, 1, "M", 1)
    return fr


@_st("rune_strike", "룬 타격", "룬 문자가 번쩍 새겨지며 터짐.", (32, 32), 20, (16, 16), hit=2)
def rune_strike():
    fr = burst(32, 32, 9, flash=4, star=10, ring=(5, 13), sparks=6, spark_kind="star", seed=3413)
    for f, c in enumerate(fr):
        if f < 5:
            c.icon("rune2", 16, 16, scale=2, dim=max(0, f - 2))
    return fr


@_st("book_page", "책장 탄", "펄럭이는 마법서 책장이 날아감 (투사체).", (32, 16), 14, (26, 8), hit=-1, anchor="projectile", loop=True)
def book_page():
    fr = frames_of(32, 16, 6)
    for f, c in enumerate(fr):
        w = [6, 4, 2, 4, 6, 6][f]
        c.put((np.abs(c.X - 24) < w / 2 + .5) * (np.abs(c.Y - 8) < 4.5), "M", thr=0.5, lo=1, hi=1)
        c.put((np.abs(c.X - 24) < w / 2 + 1.5) * (np.abs(c.Y - 8) < 5.5) * ~((np.abs(c.X - 24) < w / 2 + .5) * (np.abs(c.Y - 8) < 4.5)), "M", thr=0.5, lo=4, hi=4)
        for i in range(4):
            c.dot(18 - i * 4, 8 + math.sin(i + f) * 2, "M", 1 + i)
    return fr


@_st("scepter_light", "홀의 빛", "위에서 작은 빛기둥 + 후광이 내려앉음. 축복 지팡이.", (32, 48), 16, (16, 44), hit=3, anchor="feet", variants=["holy", "gold", "heal", "arcane"])
def scepter_light():
    fr = pillar(32, 48, 12, ground=44, width=4.5, height=40, rise=2, hold=5, particles=6, p_kind="plus", seed=3415, top="flat")
    for f, c in enumerate(fr):
        if 2 <= f <= 9:
            c.put(c.ring(16, 8, 6, 1.1, .35), "M", thr=0.3, lo=0, hi=2)
    return fr


@_st("staff_plant", "지팡이 꽂기", "땅에 지팡이를 꽂자 발밑 마법진이 퍼짐.", (64, 48), 16, (32, 40), hit=4, anchor="feet")
def staff_plant():
    mc = magic_circle(64, 48, 12, cx=32, cy=40, r=26, sides=4, runes=6, seed=3416)
    for f, c in enumerate(mc):
        c.line(32, 40, 32, 8, "A", 1, 2)
        c.put(c.disc(32, 8, 2.6 + (f < 4)), "M", thr=0.1, lo=0, hi=2)
    return mc


@_st("wand_sparkle", "반짝 마법", "톡 치면 별·하트 반짝이가 팡. 귀여운 마법 효과.", (32, 32), 18, (16, 16), hit=0, variants=["pink", "gold", "arcane", "heal"])
def wand_sparkle():
    fr = burst(32, 32, 10, flash=3, star=8, ring=(4, 12), sparks=6, spark_kind="star", sparkles=5, seed=3417)
    for f, c in enumerate(fr):
        if 2 <= f <= 7:
            c.icon("heart", 16 + (f - 2) * 1.5, 12 - (f - 2) * 1.5, dim=max(0, f - 5))
    return fr


@_st("staff_impact", "마력 착탄", "둥근 마력 섬광 + 별 조각. 마법 지팡이 명중.", (32, 32), 22, (16, 16), hit=0)
def staff_impact():
    return burst(32, 32, 8, flash=5, star=0, shape_kind="circle", ring=(5, 13), sparks=6, spark_kind="star", seed=3418)


@_st("spirit_bolt", "정령탄", "흐느적거리는 꼬리의 정령 구슬 (투사체).", (32, 16), 14, (25, 8), hit=-1, anchor="projectile", loop=True,
     variants=["nature", "arcane", "holy", "ice", "fire"])
def spirit_bolt():
    return projectile(32, 16, 6, head="orb", trail="wave", seed=3419, head_r=3.6)


@_st("star_drop", "별 낙하", "대상 위로 별 하나가 떨어져 팡 터짐.", (32, 64), 18, (16, 58), hit=4, anchor="feet", variants=["gold", "arcane", "holy", "pink"])
def star_drop():
    fr = frames_of(32, 64, 12)
    bb = burst(32, 32, 8, flash=4, star=10, ring=(5, 13), sparks=6, spark_kind="star", seed=3420)
    sp = spinner(16, 16, 4, "star", size=5, blur=False)
    for f, c in enumerate(fr):
        if f < 4:
            y = 4 + f * 13
            stamp(c, sp, 16, y, f % 4, (8, 8))
            c.line(16, y - 10, 16, y - 4, "M", 4, 2)
        else:
            stamp(c, bb, 16, 54, f - 4, (16, 16))
    return fr


# ================================================================== SCYTHE / WHIP
SC = ["dark", "steel", "blood", "poison", "fire"]


def _sc(name, ko, desc, size, fps, pivot, hit=2, anchor="center", variants=SC, loop=False, tags=()):
    return effect(name, "scythe", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_sc("scythe_reap", "낫 베기", "크게 휘어진 낫 궤적 (안쪽으로 굽은 날).", (64, 64), 22, (32, 32))
def scythe_reap():
    fr = sweep(64, 64, 10, R=26, a0=-2.6, a1=.9, wmax=8, sparks=5, seed=3501)
    for f, c in enumerate(fr):
        if 2 <= f <= 5:
            a = .9
            ex, ey = 32 + math.cos(a) * 26, 32 + math.sin(a) * 26
            c.put(c.ring(ex - 6, ey - 2, 7, 1.4) * (c.Y > ey - 3), "M", thr=0.3, lo=1, hi=3)
    return fr


@_sc("scythe_spin", "낫 회전", "낫을 한 바퀴 크게 돌려 주변을 베어냄.", (64, 48), 22, (32, 26), hit=3)
def scythe_spin():
    return sweep(64, 48, 11, cx=32, cy=26, R=28, a0=-3.4, a1=2.7, sy=.45, wmax=8, inner=True, seed=3502)


@_sc("scythe_harvest", "수확", "넓게 베어낸 자리에서 작은 영혼이 낫 쪽으로 빨려 옴.", (80, 64), 20, (40, 34), hit=2)
def scythe_harvest():
    fr = sweep(80, 64, 16, cx=40, cy=34, R=32, a0=-2.8, a1=.6, wmax=9, seed=3503)
    for f, c in enumerate(fr):
        if f >= 5:
            for i in range(3):
                t = min(1, (f - 5 - i) / 8)
                if t >= 0:
                    x = 66 - i * 6 - t * 30; y = 46 - i * 4 - math.sin(t * math.pi) * 10
                    c.icon("ghost", x, y, dim=int(t * 3))
    return fr


@_sc("death_scythe", "사신의 낫", "하늘에서 거대한 낫이 내려오듯 세로로 벰 + 해골 섬광.", (64, 80), 18, (32, 50), hit=3, tags=["shake"], variants=["dark", "blood", "smoke", "poison"])
def death_scythe():
    fr = sweep(64, 80, 14, cx=14, cy=40, R=34, a0=-1.5, a1=1.4, wmax=12, sparks=6, seed=3504)
    for f, c in enumerate(fr):
        if 3 <= f <= 8:
            c.icon("skull", 40, 40, scale=2, dim=max(0, f - 6))
        if f == 3:
            c.put(c.disc(40, 40, 16), "M", thr=0.05, lo=0, hi=1)
    return fr


@_sc("scythe_throw", "낫 투척", "빙글빙글 도는 낫 (투사체). 부메랑처럼 돌아오게 쓰기.", (32, 32), 18, (24, 16), hit=-1, anchor="projectile", loop=True)
def scythe_throw():
    return spinner(32, 32, 8, "sickle", cx=20, cy=16, size=8, trail=1)


@_sc("chain_sickle", "사슬낫", "사슬 끝 갈고리 낫이 휘감기며 뻗어 나감 (기준점 = 손).", (96, 32), 22, (4, 16), hit=3, variants=["steel", "dark", "blood", "gold"])
def chain_sickle():
    return whip(96, 32, 11, x0=4, y0=16, length=84, waves=1.6, amp=7, chain=True, hook=True, seed=3506)


@_sc("whip_lash", "채찍", "채찍이 물결치며 뻗어 끝에서 딱 소리 섬광 (기준점 = 손).", (96, 32), 24, (4, 16), hit=3, variants=["earth", "steel", "blood", "dark", "fire"])
def whip_lash():
    return whip(96, 32, 10, x0=4, y0=16, length=86, waves=1.5, amp=7, seed=3507)


@_sc("whip_crack", "채찍 딱", "채찍 끝이 터지는 순간의 섬광 + 소리 링.", (32, 32), 24, (16, 16), hit=0, variants=["holy", "steel", "fire", "electric"])
def whip_crack():
    fr = frames_of(32, 32, 7)
    for f, c in enumerate(fr):
        if f < 3:
            c.put(c.star(16, 16, 9 - f * 2, 9 - f * 2, 1.2, .4), "M", thr=0.15, lo=0, hi=2)
        for i in range(2):
            t = f - i
            if 0 <= t < 5:
                c.put(c.ring(16, 16, 4 + t * 2.5, .8), "M", thr=0.35, lo=1 + t, hi=5)
    return fr


@_sc("whip_spin", "채찍 회전", "채찍을 머리 위로 크게 돌려 둘레를 후려침.", (64, 48), 22, (32, 26), hit=3, variants=["earth", "steel", "blood", "dark", "fire"])
def whip_spin():
    fr = frames_of(64, 48, 10)
    for f, c in enumerate(fr):
        a0 = f * .9
        for i in range(24):
            t = i / 23
            a = a0 + t * 3.2
            rr_ = 6 + t * 22
            c.dot(32 + math.cos(a) * rr_, 26 + math.sin(a) * rr_ * .45, "M", max(0, min(5, int(1 + (1 - t) * 3 + max(0, f - 6)))))
        if f in (3, 6):
            a = a0 + 3.2
            c.put(c.star(32 + math.cos(a) * 28, 26 + math.sin(a) * 12.6, 6, 6, 1.2), "M", thr=0.2, lo=0, hi=2)
    return fr


@_sc("whip_bind", "채찍 휘감기 (지속)", "채찍이 몸을 나선으로 칭칭 감음 (반복). 묶기.", (32, 48), 10, (16, 43), hit=-1, anchor="feet", loop=True, variants=["earth", "steel", "nature", "dark"])
def whip_bind():
    fr = frames_of(32, 48, 8)
    for f, c in enumerate(fr):
        for i in range(60):
            t = i / 59
            a = t * TAU * 3.2 + f * TAU / 8 * .5
            x = 16 + math.cos(a) * 10
            y = 40 - t * 30 + math.sin(a) * 2.5
            front = math.sin(a) > 0
            c.dot(x, y, "M", 1 if front else 4)
    return fr


@_sc("whip_double", "쌍채찍", "두 줄 채찍이 높이를 엇갈려 연달아 휘몰아침.", (96, 48), 24, (4, 24), hit=3, variants=["earth", "steel", "blood", "dark", "fire"])
def whip_double():
    a = whip(96, 48, 10, x0=4, y0=18, length=86, waves=1.5, amp=6, seed=3511)
    b = delay(whip(96, 48, 10, x0=4, y0=30, length=86, waves=1.7, amp=6, seed=3512), 2)
    return merge(a, b)


@_sc("fire_whip", "화염 채찍", "불길을 두른 채찍이 뻗어 끝에서 화르륵.", (96, 32), 24, (4, 16), hit=3, variants=["fire", "dark", "holy", "ice"])
def fire_whip():
    fr = whip(96, 32, 11, x0=4, y0=16, length=86, waves=1.5, amp=7, thick=2.4, seed=3513)
    r = rng(3513)
    em = []
    for f, c in enumerate(fr):
        if f < 7:
            for _ in range(3):
                x = r.uniform(10, 4 + 86 * min(1, (f + 1) / 4))
                em.append(Particle(x, 16 + r.uniform(-4, 4), r.uniform(-.3, .3), -r.uniform(.5, 1.2), 5))
        for p in em:
            if p.alive:
                shape(c, "ember", p.x, p.y, p.k, "M", 1)
                p.step()
    return fr


@_sc("thorn_whip", "가시 채찍", "가시가 돋친 덩굴 채찍이 휘감겨 뻗음.", (96, 32), 22, (4, 16), hit=3, variants=["nature", "poison", "dark", "earth"])
def thorn_whip():
    fr = whip(96, 32, 10, x0=4, y0=16, length=86, waves=1.5, amp=7, thick=2.2, seed=3514)
    for f, c in enumerate(fr):
        ext = min(1, (f + 1) / 4)
        for i in range(8):
            s = (i + .5) / 8
            if s > ext:
                continue
            x = 4 + 86 * ext * s
            ampk = 7 * (1 - min(1, f / 4)) + (1.2 if f >= 4 else 0)
            y = 16 + math.sin(s * 1.5 * TAU - f * 1.4) * ampk * s
            sg = 1 if i % 2 else -1
            c.line(x, y, x + 1, y + sg * 3, "M", 2, 4)
    return fr


@_sc("electric_whip", "전기 채찍", "번개가 튀는 채찍 — 지나간 자리에 지지직.", (96, 32), 24, (4, 16), hit=3, variants=["electric", "holy", "arcane"])
def electric_whip():
    fr = whip(96, 32, 10, x0=4, y0=16, length=86, waves=1.5, amp=7, seed=3515)
    for f, c in enumerate(fr):
        if 1 <= f <= 7:
            rr = np.random.default_rng(3515 + f)
            for _ in range(2):
                x = rr.uniform(10, 4 + 86 * min(1, (f + 1) / 4))
                draw_bolt(c, bolt_points(x, 16, x + rr.uniform(-6, 6), 16 + rr.uniform(-9, 9), 3, 3, rr), core=0, glow=3, thick=False)
    return fr


@_sc("scythe_wave", "낫 참격파", "휘어진 낫 모양 기운이 날아감 (투사체).", (48, 32), 16, (40, 16), hit=-1, anchor="projectile", loop=True)
def scythe_wave():
    fr = frames_of(48, 32, 4)
    for f, c in enumerate(fr):
        _crescent(c, 26, 16, 14, -1.5, 1.5, 1, 0, 6, 1, sy=1, inner=True)
        c.put(c.ring(36, 26, 5, 1.2) * (c.Y > 24), "M", thr=0.3, lo=1, hi=3)
        for i in range(3):
            c.line(2, 8 + i * 8, 10 - (f + i) % 3 * 2, 8 + i * 8, "M", 3, 4)
    return fr


@_sc("scythe_uppercut", "낫 올려베기", "아래에서 위로 낫을 쳐올림.", (48, 64), 22, (24, 40))
def scythe_uppercut():
    return sweep(48, 64, 10, cx=16, cy=36, R=28, a0=1.6, a1=-1.4, wmax=8, seed=3517)


@_sc("reaper_mark", "사신 표식 (지속)", "머리 위 해골 둘레를 낫 모양 호가 돎 (반복). 즉사·처형 대상.", (32, 32), 10, (16, 26), hit=-1, anchor="head", loop=True,
     variants=["dark", "blood", "smoke"])
def reaper_mark():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        a = TAU * f / 8
        _crescent(c, 16, 14, 12, a, a + 2.0, 1, 0, 2.6, 1, sy=1, inner=False)
        c.icon("skull", 16, 14)
    return fr


@_sc("soul_reap", "영혼 거두기", "대상(오른쪽)에서 영혼이 빠져나와 곡선을 그리며 왼쪽으로 빨려 감.", (64, 48), 16, (8, 30), hit=-1,
     variants=["dark", "holy", "mana", "poison"])
def soul_reap():
    fr = frames_of(64, 48, 14)
    for f, c in enumerate(fr):
        t = min(1, f / 11)
        x = 56 - 48 * t; y = 30 - math.sin(t * math.pi) * 18
        if f < 13:
            c.icon("ghost", x, y, dim=max(0, f - 10))
            for i in range(1, 4):
                tt = max(0, t - i * .06)
                c.dot(56 - 48 * tt, 34 - math.sin(tt * math.pi) * 18, "M", 2 + i)
        if f >= 11:
            c.put(c.ring(8, 30, 3 + (f - 11) * 2, 1), "M", thr=0.3, lo=1, hi=4)
    return fr


@_sc("scythe_impact", "낫 착탄", "휘어진 섬광이 박히는 타격.", (32, 32), 24, (16, 16), hit=0)
def scythe_impact():
    fr = frames_of(32, 32, 7)
    for f, c in enumerate(fr):
        if f < 4:
            _crescent(c, 12, 16, 10, -1.2, 1.2, 1, f * .25, 4 - f, 1, sy=1, inner=False)
        if 1 <= f <= 5:
            c.put(c.ring(20, 16, 3 + f * 2, 1), "M", thr=0.3, lo=f, hi=5)
    return fr


@_sc("whip_flurry", "채찍 난타", "네 줄기 채찍이 높낮이를 바꿔 연달아 후려침.", (96, 56), 26, (4, 28), hit=3, variants=["earth", "steel", "blood", "dark", "fire"])
def whip_flurry():
    ls = [delay(whip(96, 56, 10, x0=4, y0=y, length=84, waves=1.4 + i * .1, amp=5, seed=3520 + i), i * 2) for i, y in enumerate((28, 16, 40, 22))]
    return merge(*ls)


# ================================================================== THROW
TH = ["steel", "gold", "fire", "poison", "dark"]


def _th(name, ko, desc, size, fps, pivot, hit=-1, anchor="projectile", variants=TH, loop=True, tags=()):
    return effect(name, "throw", size, fps, ko, desc, variants, loop=loop, pivot=pivot, hit=hit, anchor=anchor, tags=list(tags))


@_th("shuriken", "수리검", "빙글빙글 도는 네 갈래 수리검 (투사체).", (16, 16), 24, (12, 8))
def shuriken():
    return spinner(16, 16, 4, "shuriken4", size=6, blur=True)


@_th("shuriken6", "6갈래 수리검", "여섯 갈래 별 수리검 (투사체).", (16, 16), 24, (12, 8))
def shuriken6():
    return spinner(16, 16, 4, "shuriken6", size=6, blur=True)


@_th("kunai", "쿠나이 투척", "곧게 날아가는 쿠나이 + 고리 꼬리 (투사체).", (32, 16), 18, (29, 8))
def kunai():
    fr = frames_of(32, 16, 4)
    for f, c in enumerate(fr):
        shaded(c, poly(c, [(18, 7), (24, 5.5), (31, 8), (24, 10.5), (18, 9)]), lo=0, hi=5)
        c.line(11, 8, 18, 8, "A", 2, 3)
        c.put(c.ring(9, 8, 2, .8), "A", thr=0.2, lo=1, hi=3)
        c.line(1, 8, 6, 8 + (f % 2), "M", 4, 3)
    return fr


@_th("boomerang", "부메랑", "휙휙 회전하며 날아가는 부메랑 (투사체).", (32, 32), 20, (20, 16), variants=["earth", "steel", "gold", "fire"])
def boomerang():
    return spinner(32, 32, 8, "boomerang", cx=16, cy=16, size=8)


@_th("chakram", "차크람", "칼날 고리가 회전하며 날아감 (투사체).", (32, 32), 22, (20, 16))
def chakram():
    return spinner(32, 32, 6, "chakram", cx=16, cy=16, size=7, blur=False)


@_th("bomb_throw", "폭탄 투척", "도화선이 지글거리는 폭탄 (투사체). 포물선으로 던지기.", (16, 16), 14, (8, 8), variants=["smoke", "steel", "fire"])
def bomb_throw():
    return projectile(16, 16, 6, head="bomb", trail="smoke", hx=8, hy=9, head_r=4, trail_len=8, seed=3606)


@_th("molotov", "화염병", "불붙은 병이 빙글 돌며 날아감 (투사체).", (16, 16), 18, (8, 8), variants=["fire", "poison", "ice", "holy"])
def molotov():
    fr = frames_of(16, 16, 6)
    for f, c in enumerate(fr):
        a = TAU * f / 6
        pts = rot_pts([(-3, -2), (2, -2), (4, -1), (6, -1), (6, 1), (4, 1), (2, 2), (-3, 2)], 8, 8, a)
        shaded(c, poly(c, pts), lo=2, hi=5)
        tx, ty = 8 + math.cos(a) * 7, 8 + math.sin(a) * 7
        c.put(c.disc(tx, ty, 2), "M", thr=0.1, lo=0, hi=2)
        c.dot(tx - math.cos(a) * 2 - 1, ty - 2, "M", 3)
    return fr


@_th("molotov_burst", "화염병 깨짐", "쨍그랑 유리 조각 + 바닥에 불길이 확 번짐.", (64, 40), 16, (32, 32), hit=1, anchor="feet", loop=False, variants=["fire", "poison", "ice", "holy"])
def molotov_burst():
    nz = Noise(3608, 64, 8)
    r = rng(3608)
    gl = [Particle(32, 30, math.cos(a) * s, -abs(math.sin(a)) * s, 6, g=.35) for a, s in [(r.uniform(0, TAU), r.uniform(1.5, 3)) for _ in range(8)]]
    fr = frames_of(64, 40, 14)
    for f, c in enumerate(fr):
        k = min(1, f / 4) * (1 if f < 10 else (14 - f) / 4)
        if f >= 1:
            c.put(flame_field(c, 32 - 26 * k, 32 + 26 * k, 33, 16 * k, f, 8, nz), "M", thr=0.25, lo=0, hi=5)
        for p in gl:
            if p.alive:
                c.dot(p.x, p.y, "A", 1 + int(p.k * 2))
                p.step()
        if f == 0:
            c.put(c.disc(32, 30, 5), "M", thr=0.05, lo=0, hi=1)
    return fr


@_th("bomb_blast", "폭탄 폭발", "펑! 폭탄 터짐 + 파편 + 연기.", (48, 48), 16, (24, 30), hit=1, anchor="center", loop=False, variants=["fire", "smoke", "arcane", "poison"], tags=["shake"])
def bomb_blast():
    return _explosion(48, 48, 12, .8, 3609)


@_th("net_throw", "그물", "던진 그물이 펼쳐져 대상 위로 덮침 (기준점 = 발밑).", (48, 48), 16, (24, 44), hit=6, anchor="feet", loop=False, variants=["earth", "steel", "nature", "arcane"])
def net_throw():
    fr = frames_of(48, 48, 12)
    for f, c in enumerate(fr):
        k = min(1, (f + 1) / 6)
        w = 6 + 16 * k
        top = 10 + 14 * k
        for i in range(7):
            t = i / 6
            x = 24 - w + 2 * w * t
            c.line(24 + (x - 24) * .3, top - 8 * (1 - k), x, 44, "M", 2, 3)
        for j in range(4):
            y = top + (44 - top) * (j + 1) / 4
            ww = w * (.3 + .7 * (j + 1) / 4)
            c.line(24 - ww, y, 24 + ww, y, "M", 2, 3)
        if f >= 6:
            c.put(c.ring(24, 44, w, 1, .3), "M", thr=0.3, lo=3, hi=5)
    return fr


@_th("caltrops", "마름쇠", "바닥에 뾰족한 쇳조각이 흩뿌려지며 반짝 (설치형).", (64, 24), 14, (32, 18), hit=4, anchor="feet", loop=False, variants=["steel", "gold", "poison", "dark"])
def caltrops():
    r = rng(3611)
    sp = [(r.uniform(6, 58), r.uniform(14, 21), r.uniform(-1, 1)) for _ in range(10)]
    fr = frames_of(64, 24, 12)
    for f, c in enumerate(fr):
        for i, (x, y, v) in enumerate(sp):
            t = min(1, f / 5)
            xx = 32 + (x - 32) * t; yy = 8 + (y - 8) * t - math.sin(t * math.pi) * 6
            c.dot(xx, yy, "M", 2); c.dot(xx - 1, yy + 1, "M", 3); c.dot(xx + 1, yy + 1, "M", 3); c.dot(xx, yy - 1, "M", 1)
            if f >= 6 and (f + i) % 4 == 0:
                c.sparkle(xx, yy - 1, 1, "M", 0)
    return fr


@_th("shuriken_rain", "수리검 비", "범위에 수리검이 빙글 돌며 우수수 떨어져 꽂힘.", (96, 64), 20, (48, 54), hit=3, anchor="area", loop=False)
def shuriken_rain():
    r = rng(3612)
    sp = spinner(16, 16, 4, "shuriken4", size=5, blur=False)
    items = [(r.uniform(10, 86), r.uniform(50, 58), i * 1.1) for i in range(10)]
    fr = frames_of(96, 64, 18)
    for f, c in enumerate(fr):
        for (x, y, t0) in items:
            t = f - t0
            if 0 <= t < 4:
                k = t / 4
                stamp(c, sp, x - 20 * (1 - k), y - 50 * (1 - k), f % 4, (8, 8))
            elif 4 <= t < 8:
                stamp(c, sp, x, y, 0, (8, 8))
                if t == 4:
                    c.put(c.ring(x, y + 2, 4, 1, .5), "M", thr=0.3, lo=1, hi=4)
    return fr


@_th("dart", "다트", "작고 빠른 침 (투사체). 마비침·독침.", (16, 8), 20, (14, 4), variants=["steel", "poison", "gold", "dark"])
def dart():
    fr = frames_of(16, 8, 4)
    for f, c in enumerate(fr):
        c.line(5, 4, 14, 4, "M", 2, 0)
        c.dot(3, 3, "A", 1); c.dot(3, 5, "A", 1); c.dot(4, 4, "A", 2)
        c.dot(0 + f % 2, 4, "M", 4)
    return fr


@_th("rock_throw", "돌 던지기", "굴러가며 날아가는 돌덩이 (투사체).", (16, 16), 14, (12, 8), variants=["rock", "earth", "ice", "fire"])
def rock_throw():
    return projectile(16, 16, 6, head="rock", trail="smoke", hx=9, hy=8, head_r=4, trail_len=7, seed=3614)


@_th("snowball", "눈덩이", "하얀 눈덩이 + 눈가루 꼬리 (투사체).", (16, 16), 14, (12, 8), variants=["ice", "holy", "steel"])
def snowball():
    return projectile(16, 16, 6, head="orb", trail="sparkle", hx=10, hy=8, head_r=3.6, trail_len=8, seed=3615)


@_th("snowball_hit", "눈덩이 맞음", "퍽! 눈덩이가 부서지며 하얀 가루가 튐.", (32, 32), 20, (16, 16), hit=0, anchor="center", loop=False, variants=["ice", "holy", "steel"])
def snowball_hit():
    return puffs(32, 32, 9, count=7, spread=8, rise=.2, r0=2, r1=5, seed=3616, grp="M", flash=True)


@_th("potion_throw", "물약 투척", "빙글 도는 물약병 (투사체). 회복·독 물약 던지기.", (16, 16), 18, (8, 8), variants=["blood", "heal", "poison", "mana", "arcane"])
def potion_throw():
    fr = frames_of(16, 16, 6)
    for f, c in enumerate(fr):
        c.icon("potion", 8, 8, flip=f >= 3)
        if f % 3 == 0:
            c.sparkle(12, 3, 1, "M", 0)
    return fr


@_th("potion_splash", "물약 깨짐", "병이 깨지며 물보라 + 거품 + 색 연기가 퍼짐. 범위 회복·독.", (64, 40), 16, (32, 32), hit=1, anchor="feet", loop=False, variants=["heal", "poison", "blood", "mana", "arcane"])
def potion_splash():
    fr = frames_of(64, 40, 14)
    r = rng(3618)
    dr = [Particle(32, 30, math.cos(a) * s, -abs(math.sin(a)) * s * 1.4, 7, g=.3) for a, s in [(r.uniform(0, TAU), r.uniform(1.2, 2.6)) for _ in range(10)]]
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(32, 30, 5), "M", thr=0.05, lo=0, hi=1)
        k = min(1, f / 5)
        c.put(c.disc(32, 33, 24 * k, .3) * .8, "M", thr=0.25, lo=2, hi=4)
        for p in dr:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3), 2 if p.k < .5 else 1)
                p.step()
        if f >= 3:
            for i in range(4):
                shape(c, "bubble", 14 + i * 12, 32 - ((f * 2 + i * 5) % 14), ((f + i) % 7) / 7, "M", 1)
    return fr


@_th("ricochet", "도탄", "튕겨 나가는 탄의 지그재그 궤적 + 튈 때마다 불꽃.", (64, 48), 24, (4, 24), hit=-1, anchor="center", loop=False, variants=["steel", "gold", "fire", "electric"])
def ricochet():
    pts = [(4, 24), (24, 6), (42, 40), (60, 14)]
    fr = frames_of(64, 48, 12)
    for f, c in enumerate(fr):
        k = min(3, f / 2.5)
        seg = int(k)
        for i in range(min(seg, 3)):
            a, b = pts[i], pts[i + 1]
            c.line(a[0], a[1], b[0], b[1], "M", min(5, 3 + (f - i * 3) // 3), min(5, 2 + (f - i * 3) // 3))
            if 0 <= f - (i + 1) * 2.5 < 3:
                c.put(c.star(b[0], b[1], 5, 5, 1), "M", thr=0.2, lo=0, hi=2)
        if seg < 3:
            a, b = pts[seg], pts[seg + 1]
            t = k - seg
            x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            c.line(a[0], a[1], x, y, "M", 2, 0)
            c.dot(x, y, "M", 0, 2)
    return fr


@_th("throw_impact", "투척 착탄", "던진 무기가 탁 꽂히는 짧은 섬광 + 파편.", (32, 32), 24, (16, 16), hit=0, anchor="center", loop=False)
def throw_impact():
    return impact_star(32, 32, 7, size=8, sparks=6, seed=3620)
