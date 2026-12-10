"""Element effects 2: dark, holy, poison, nature, arcane."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import (TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs, pillar, spikes, _tri, nova,
                     rain, aura_loop, tick_pop, cloud_loop, vortex_loop, magic_circle, orbit_loop, bob_loop)
from fx_elements import paste, convex, shade_fill


def sine_vine(c, x0, y0, length, f_grow, amp, freq, phase, idx0=1, idx1=4, thorns=False, up=True):
    """Wavy vertical line from (x0, y0) upward, drawn up to fraction f_grow."""
    n = int(length * f_grow)
    prev = None
    for i in range(n):
        y = y0 - i if up else y0 + i
        x = x0 + math.sin(i * freq + phase) * amp * min(1, i / 6)
        idx = idx0 + int((idx1 - idx0) * i / max(1, length))
        if prev:
            c.line(prev[0], prev[1], x, y, "M", idx, idx)
            c.dot(x + 1, y, "M", min(5, idx + 1))
        if thorns and i % 6 == 3:
            s = 1 if (i // 6) % 2 else -1
            c.dot(x + s * 2, y - 1, "M", min(5, idx + 1)); c.dot(x + s * 3, y - 2, "M", min(5, idx + 2))
        prev = (x, y)
    return prev


# ================================================================== DARK
@effect("dark_burst", "dark", (48, 48), 18, "어둠 폭발", "보랏빛 섬광 + 검은 연기가 퍼짐.", ["dark", "blood", "poison"], hit=1)
def dark_burst():
    return burst(48, 48, 11, flash=6, star=18, shape_kind="spiky", spiky_n=7, ring=(8, 20), ring_grp="A", sparks=8,
                 spark_kind="dot2", spark_sp=(1.8, 2.8), smoke=7, sparkles=0, seed=101)


@effect("shadow_spikes", "dark", (64, 40), 18, "그림자 가시", "바닥 그림자에서 검은 가시가 여러 개 솟음.", ["dark", "blood", "ice"],
        pivot=(32, 36), hit=1, anchor="feet")
def shadow_spikes():
    items = [(32, 30, 3.5, 0, 0), (22, 22, 3, 1, -.25), (42, 24, 3, 1, .25), (14, 14, 2.5, 2, -.4), (50, 16, 2.5, 2, .4)]
    fr = spikes(64, 40, 12, 36, items, "thorn", seed=102, dust=False)
    for f, c in enumerate(fr):
        if f < 10:
            c.put(c.disc(32, 37, 26, .2), "M", thr=0.2, lo=5, hi=5, under=True)
    return fr


@effect("curse_mark", "dark", (32, 32), 10, "저주 표식", "머리 위에서 도는 저주 문양 + 해골 (반복). 저주 상태.", ["dark", "blood", "poison"],
        hit=-1, anchor="head", loop=True)
def curse_mark():
    fr = magic_circle(32, 32, 8, 16, 16, 13, sy=1.0, mode="loop", sides=5, runes=5, seed=103, inner=.66, glow=False)
    for f, c in enumerate(fr):
        c.icon("skull", 16, 16 + (1 if f in (2, 3, 4) else 0))
    return fr


@effect("void_rift", "dark", (32, 48), 16, "공허 균열", "공간이 세로로 찢어져 열렸다 닫힘, 주변을 빨아들임.", ["dark", "arcane", "blood"], hit=3)
def void_rift():
    r = rng(104)
    parts = [(r.uniform(0, TAU), r.uniform(10, 16), r.random()) for _ in range(14)]
    fr = frames_of(32, 48, 14)
    for f, c in enumerate(fr):
        open_ = [.1, .35, .7, 1, 1, 1, 1, 1, 1, 1, .8, .5, .25, 0][f]
        if open_ > 0:
            w = 6 * open_
            d = np.abs(c.X - 16) / np.maximum(w * np.clip(1 - ((c.Y - 24) / 20) ** 2, 0, 1), .01)
            jag = np.sin(c.Y * 1.3 + f) * .25
            inside = (d < 1 + jag) & (np.abs(c.Y - 24) < 20)
            rim = inside & (d > .55 + jag)
            c.put(np.where(inside, 1, 0) * 1.0, "M", thr=0.5, lo=5, hi=5)
            c.code[rim] = 1 + 2
            c.code[inside & (d > .8 + jag)] = 1 + 1
        if 2 <= f <= 11:
            for (a, rad, p0) in parts:
                ph = (p0 + f * .12) % 1
                rr = rad * (1 - ph)
                c.dot(16 + math.cos(a) * rr * .8, 24 + math.sin(a) * rr * 1.3, "A", int((1 - ph) * 3))
        if f == 3:
            c.put(c.ring(16, 24, 12, 1.0, 1.4), "A", thr=0.3, lo=0)
    return fr


@effect("soul_drain", "dark", (64, 24), 14, "영혼 흡수", "왼쪽(대상)에서 오른쪽(시전자)으로 빨려가는 영혼 줄기 (반복). 기준점 = 오른쪽 끝.", ["dark", "heal", "blood"],
        pivot=(62, 12), hit=-1, anchor="center", loop=True)
def soul_drain():
    r = rng(105)
    motes = [(r.random(), r.uniform(-1, 1), r.uniform(0, TAU)) for _ in range(12)]
    fr = frames_of(64, 24, 8)
    for f, c in enumerate(fr):
        for strand in range(2):
            for x in range(2, 62):
                ph = TAU * f / 8
                y = 12 + math.sin(x * .2 - ph * 1 + strand * math.pi) * 4 * math.sin(math.pi * x / 64)
                if (x + f * 2) % 4 < 3:
                    c.dot(x, y, "M", 2 + strand + (1 if x < 20 else 0))
        for (p0, yo, w) in motes:
            ph = (p0 + f / 8) % 1
            x = 2 + ph * 60
            y = 12 + yo * 5 * math.sin(math.pi * ph) + math.sin(w + ph * 8) * 1
            c.sparkle(x, y, 1 if ph > .5 else 0, "M", 1 if ph > .5 else 2)
        c.put(c.disc(62, 12, 3.5 + .5 * math.sin(f * TAU / 8)), "M", thr=0.05, lo=0, hi=3)
    return fr


@effect("dark_pillar", "dark", (32, 80), 16, "암흑 기둥", "땅에서 솟는 어둠 기둥, 주변 빛이 빨려 들어감.", ["dark", "blood", "arcane"],
        pivot=(16, 76), hit=2, anchor="feet")
def dark_pillar():
    fr = pillar(32, 80, 13, ground=76, width=7, height=70, rise=3, hold=6, wobble=1.5, taper=-.1, particles=12,
                p_kind="dot", p_dir=1, seed=106, core=0.2)
    for f, c in enumerate(fr):
        if f < 10:
            c.line(16, 76 - min(70, (f + 1) * 24), 16, 76, "M", 5, 5) if f > 0 else None
    return fr


@effect("shadow_bind", "dark", (32, 48), 12, "그림자 속박", "바닥 그림자에서 검은 촉수가 몸을 휘감음 (반복). 속박 상태.", ["dark", "nature", "blood"],
        pivot=(16, 44), hit=-1, anchor="feet", loop=True)
def shadow_bind():
    fr = frames_of(32, 48, 8)
    for f, c in enumerate(fr):
        ph = TAU * f / 8
        c.put(c.disc(16, 44, 14, .3), "M", thr=0.15, lo=4, hi=5)
        for k, (x0, amp) in enumerate(((8, 3), (24, 3), (16, 4))):
            sine_vine(c, x0, 44, 30 - k * 4, 1.0, amp, .32, ph + k * 2, 3, 5)
        for y in (34, 24):
            c.put(c.ring(16, y, 10, 2.2, .3), "M", thr=0.3, lo=3, hi=5)
    return fr


# ================================================================== HOLY
@effect("holy_pillar", "holy", (32, 96), 16, "빛기둥", "하늘에서 내려오는 곧은 빛기둥 + 떠오르는 고리.", ["holy", "heal", "ice"],
        pivot=(16, 92), hit=2, anchor="feet")
def holy_pillar():
    return pillar(32, 96, 14, ground=92, width=7, height=90, rise=2, hold=7, wobble=0, taper=0, particles=10, p_kind="plus",
                  rings=3, top="flat", seed=111, flicker=False)


@effect("holy_star", "holy", (48, 48), 18, "성광", "여덟 갈래 빛이 터지는 신성한 섬광.", ["holy", "gold", "heal"], hit=1)
def holy_star():
    fr = burst(48, 48, 11, flash=5, star=22, star_w=2.2, diag=True, ring=(8, 20), ring_grp="A", sparks=8, spark_kind="plus",
               spark_sp=(1.6, 2.4), sparkles=6, seed=112)
    return fr


@effect("halo", "holy", (32, 16), 10, "후광", "머리 위에 떠 있는 빛 고리 (반복). 축복·무적 상태.", ["holy", "gold", "dark"],
        pivot=(16, 8), hit=-1, anchor="head", loop=True)
def halo():
    fr = frames_of(32, 16, 8)
    for f, c in enumerate(fr):
        y = 8 + (1 if f in (3, 4, 5) else 0)
        c.put(c.ring(16, y, 10, 2.4, .32), "M", thr=0.2, lo=0, hi=3)
        a = TAU * f / 8
        c.sparkle(16 + math.cos(a) * 10, y + math.sin(a) * 3, 1, "M", 0)
    return fr


@effect("smite", "holy", (32, 96), 20, "천벌", "하늘에서 가는 빛줄기가 꽂히고 금빛 폭발.", ["holy", "electric", "fire"], pivot=(16, 90), hit=2, anchor="feet")
def smite():
    fr = frames_of(32, 96, 11)
    for f, c in enumerate(fr):
        if f < 3:
            top = [60, 20, 0][f]
            h, s = c.seg(16, top, 16, 90, 1.2, 2.2)
            c.put(h, "M", thr=0.1, lo=0, hi=2)
        if 2 <= f <= 5:
            w = [3.5, 3, 2, 1][f - 2]
            h, s = c.seg(16, 0, 16, 90, w * .6, w)
            c.put(h, "M", thr=0.1, lo=0 if f < 4 else 2, hi=4)
        if f == 2:
            c.put(c.disc(16, 88, 10, .6), "M", thr=0.05, lo=0, hi=2)
            c.put(c.star(16, 88, 16, 10, 1.6), "M", thr=0.12, lo=0, hi=2)
        if 3 <= f <= 8:
            c.put(c.ring(16, 90, 4 + (f - 2) * 2.4, 2.0, .4), "A", thr=0.3, lo=min(3, (f - 3) // 2))
            for i in range(4):
                a = -math.pi / 2 + (i - 1.5) * .7
                d = 4 + (f - 3) * 3
                c.sparkle(16 + math.cos(a) * d, 86 + math.sin(a) * d * .8, 1, "A", min(3, (f - 3) // 2))
    return fr


@effect("light_rays", "holy", (64, 64), 16, "빛 줄기", "뒤에서 회전하며 퍼지는 빛살. 등장·각성·보상 연출.", ["holy", "gold", "arcane"], hit=2)
def light_rays():
    fr = frames_of(64, 64, 14)
    for f, c in enumerate(fr):
        k = [.3, .6, .9, 1, 1, 1, 1, 1, 1, .85, .7, .5, .3, .15][f]
        th = np.arctan2(c.Y - 32, c.X - 32) + f * .06
        rr = np.hypot(c.X - 32, c.Y - 32)
        rays = np.clip(np.cos(th * 8) * 1.6 - .6, 0, 1)
        heat = rays * np.clip(1 - rr / (30 * k + 1), 0, 1) * k
        c.put(heat, "M", thr=0.12, lo=1, hi=5)
        c.put(c.disc(32, 32, 7 * k), "M", thr=0.05, lo=0, hi=2)
    return fr


@effect("sanctuary", "holy", (96, 40), 12, "성역", "넓은 바닥 마법진 위로 빛 가루가 떠오름 (반복). 아군 보호 장판.", ["holy", "heal", "arcane"],
        pivot=(48, 24), hit=-1, anchor="area", loop=True)
def sanctuary():
    fr = magic_circle(96, 40, 8, 48, 24, 44, sy=.36, mode="loop", sides=8, runes=12, seed=116)
    r = rng(116)
    motes = [(r.uniform(-40, 40), r.random()) for _ in range(12)]
    for f, c in enumerate(fr):
        for (x, p0) in motes:
            ph = (p0 + f / 8) % 1
            shape(c, "plus", 48 + x * (1 - ph * .3), 24 + abs(x) * .1 - ph * 22, ph, "M", 0)
    return fr


@effect("feathers", "holy", (48, 48), 12, "깃털", "빛나는 깃털이 흩날리며 내려옴. 부활·축복.", ["holy", "pink", "dark"], hit=0)
def feathers():
    r = rng(117)
    fs = [(r.uniform(8, 40), r.uniform(-10, 10), r.uniform(0, TAU), int(r.integers(0, 4))) for _ in range(7)]
    fr = frames_of(48, 48, 14)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 18, 9), "M", thr=0.05, lo=0, hi=2)
        if f == 1:
            c.put(c.ring(24, 18, 12, 1.5), "M", thr=0.3, lo=1, hi=4)
        for (x, y0, w, d) in fs:
            t = f - d * .5
            if t < 0:
                continue
            y = 10 + y0 * .3 + t * 2.6
            xx = x + math.sin(w + t * .7) * 4
            if y < 46:
                c.icon("feather", xx, y, dim=min(3, max(0, int(t) - 9)), flip=math.cos(w + t * .7) > 0)
    return fr


# ================================================================== POISON
@effect("poison_cloud", "poison", (64, 40), 10, "독구름", "부글거리는 독 안개 (반복). 독 장판.", ["poison", "dark", "smoke"],
        pivot=(32, 30), hit=-1, anchor="area", loop=True)
def poison_cloud():
    return cloud_loop(64, 40, 8, 32, 24, 28, 13, grp="S", bubbles=6, seed=121, dens=1.0)


@effect("acid_splash", "poison", (48, 32), 18, "산성 튀김", "산성액이 튀고 치익 연기가 남.", ["poison", "fire", "dark"], pivot=(24, 24), hit=0, anchor="feet")
def acid_splash():
    r = rng(122)
    fr = frames_of(48, 32, 11)
    drops = []
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 24, 6, .6), "M", thr=0.05, lo=0, hi=2)
            for i in range(10):
                a = -math.pi / 2 + (i - 4.5) * .3
                drops.append(Particle(24, 23, math.cos(a) * r.uniform(1.6, 2.8), math.sin(a) * r.uniform(1.8, 3), int(r.integers(5, 9)), g=.38))
        for p in drops:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3), 2 if p.k < .4 else 1)
                p.step()
        if 1 <= f <= 9:
            c.put(c.disc(24, 25, 9 + f * .6, .3) * (1 - f * .08), "M", thr=0.2, lo=3, hi=5, under=True)
        if 3 <= f <= 10:
            k = (f - 3) / 7
            puff_layer(c, [(18 + i * 6, 22 - k * 10 - i % 2 * 2, 1.5 + k * 2.5) for i in range(3)], "S", dissolve=k * .8, seed=f)
    return fr


@effect("poison_burst", "poison", (48, 48), 18, "독 폭발", "독 주머니가 터지며 방울·거품이 퍼짐.", ["poison", "dark", "nature"], hit=1)
def poison_burst():
    fr = burst(48, 48, 11, flash=6, star=0, shape_kind="circle", ring=(8, 20), sparks=10, spark_kind="bubble",
               spark_sp=(1.4, 2.4), spark_life=(5, 9), smoke=5, seed=123)
    return fr


@effect("toxic_pool", "poison", (64, 24), 10, "독 웅덩이", "바닥에 고인 독, 거품이 올라와 터짐 (반복).", ["poison", "dark", "blood"],
        pivot=(32, 14), hit=-1, anchor="feet", loop=True)
def toxic_pool():
    nz = Noise(124, 32, 32)
    r = rng(124)
    bub = [(r.uniform(14, 50), r.uniform(10, 18), r.random()) for _ in range(6)]
    fr = frames_of(64, 24, 8)
    for f, c in enumerate(fr):
        a = TAU * f / 8
        e = np.clip(1 - np.hypot((c.X - 32) / 28, (c.Y - 14) / 8), 0, 1)
        v = nz(c.X / 4 + math.cos(a), c.Y / 3 + math.sin(a))
        c.put(np.where(e > 0, .25 + e * .4 + v * .35, 0), "M", thr=0.15, lo=2, hi=5)
        c.put(c.ring(32, 14, 27, 1.8, .3), "M", thr=0.35, lo=4, hi=5)
        for (x, y, p0) in bub:
            ph = (p0 + f / 8) % 1
            if ph < .7:
                shape(c, "bubble", x, y - ph * 3, ph / .7 * .5, "M", 1)
            elif ph < .85:
                c.sparkle(x, y - 3, 1, "M", 1)
    return fr


@effect("poison_sting", "poison", (32, 32), 22, "독침", "따끔하게 찌르는 독침 + 녹색 방울이 뚝뚝.", ["poison", "dark", "blood"], hit=0)
def poison_sting():
    fr = burst(32, 32, 8, flash=3, star=11, star_w=1.3, diag=False, ring=(4, 11), sparks=0, seed=125)
    r = rng(125)
    drops = [Particle(16 + r.uniform(-4, 4), 18, r.uniform(-.3, .3), r.uniform(0, .5), 7, g=.3) for _ in range(4)]
    for f, c in enumerate(fr):
        if f >= 1:
            for p in drops:
                if p.alive:
                    c.icon("drop", p.x, p.y, dim=int(p.k * 3))
                    p.step()
    return fr


# ================================================================== NATURE
@effect("thorn_vine", "nature", (48, 48), 16, "가시덩굴", "땅에서 가시덩굴이 휘감아 올라왔다 시듦. 속박·공격.", ["nature", "dark", "poison"],
        pivot=(24, 44), hit=3, anchor="feet")
def thorn_vine():
    fr = frames_of(48, 48, 14)
    vines = [(14, 30, 3, .3, 0), (24, 38, 4, .25, 1.5), (34, 32, 3, .35, 3)]
    for f, c in enumerate(fr):
        g = ease_out((f + 1) / 5) if f < 5 else 1.0
        dim = max(0, f - 9)
        for (x, L, amp, fq, ph) in vines:
            end = sine_vine(c, x, 44, L, g, amp, fq, ph + f * .1, min(5, 2 + dim), min(5, 4 + dim), thorns=True)
            if end and f < 10:
                c.icon("leaf", end[0] + 2, end[1], dim=dim, flip=x > 24)
        if f < 3:
            puff_layer(c, [(24 + s * (8 + f * 4), 43, 2 + f) for s in (-1, 0, 1)], "S", seed=f)
    return fr


@effect("leaf_burst", "nature", (48, 48), 16, "나뭇잎 폭발", "나뭇잎이 사방으로 팍 흩어짐.", ["nature", "wind", "gold"], hit=0)
def leaf_burst():
    r = rng(132)
    leaves = [Particle(24, 24, math.cos(a) * s, math.sin(a) * s - .6, 10, g=.12, drag=.88)
              for a, s in [(r.uniform(0, TAU), r.uniform(2, 3.4)) for _ in range(10)]]
    fr = frames_of(48, 48, 12)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 24, 6), "M", thr=0.05, lo=0, hi=2)
        if f == 1:
            c.put(c.ring(24, 24, 9, 1.4), "M", thr=0.3, lo=1, hi=4)
        for i, p in enumerate(leaves):
            if p.alive:
                c.icon("leaf", p.x, p.y + math.sin(f * .8 + i) * 1.5, dim=min(3, max(0, int(p.k * 5) - 1)), flip=(f + i) % 4 < 2)
                p.step()
    return fr


@effect("flower_bloom", "nature", (48, 32), 14, "꽃 피움", "발밑 둘레로 꽃이 피어나고 꽃잎이 날림. 회복·정화.", ["nature", "pink", "holy"],
        pivot=(24, 22), hit=1, anchor="feet")
def flower_bloom():
    spots = [(24 + math.cos(a) * 17, 22 + math.sin(a) * 6, i) for i, a in enumerate(np.linspace(0, TAU, 9)[:-1])]
    fr = frames_of(48, 32, 14)
    for f, c in enumerate(fr):
        if f < 4:
            c.put(c.ring(24, 22, 5 + f * 4, 2.2, .35), "M", thr=0.3, lo=1 + f, hi=5)
        for (x, y, i) in spots:
            t = f - i * .5
            if 0 <= t < 11:
                dim = max(0, int(t) - 8)
                if t < 1:
                    c.dot(x, y, "M", 3)
                elif t < 2:
                    c.line(x, y, x, y - 2, "M", 3, 2)
                else:
                    c.line(x, y, x, y - 2, "M", 4, 3)
                    c.icon("flower", x, y - 4, dim=dim)
        if f >= 5:
            for j in range(4):
                ph = ((f - 5) / 9 + j / 4) % 1
                c.dot(10 + j * 9 + ph * 6, 18 - ph * 16, "A", 1 + int(ph * 2))
    return fr


@effect("root_bind", "nature", (40, 32), 12, "뿌리 속박", "발밑에서 뿌리가 솟아 다리를 휘감음 (반복). 이동 불가.", ["nature", "earth", "dark"],
        pivot=(20, 28), hit=-1, anchor="feet", loop=True)
def root_bind():
    fr = frames_of(40, 32, 8)
    for f, c in enumerate(fr):
        ph = TAU * f / 8
        c.put(c.disc(20, 28, 14, .3), "S", thr=0.3, lo=2)
        for k, (x0, d) in enumerate(((10, 1), (30, -1), (15, 1), (25, -1))):
            prev = None
            for i in range(14 - k):
                t = i / 14
                x = x0 + d * t * 8 + math.sin(i * .5 + ph + k) * 1.2
                y = 28 - i * 1.3
                if prev:
                    c.line(prev[0], prev[1], x, y, "M", 3, 3)
                    c.dot(x + 1, y, "M", 4)
                prev = (x, y)
            c.dot(prev[0], prev[1], "M", 2)
    return fr


@effect("spores", "nature", (48, 48), 10, "포자", "둥둥 떠다니며 퍼지는 포자 (반복). 수면·중독 포자.", ["nature", "poison", "pink"], hit=-1, loop=True)
def spores():
    r = rng(135)
    sp = [(r.uniform(0, TAU), r.uniform(4, 20), r.random(), r.uniform(.5, 1.5)) for _ in range(16)]
    fr = frames_of(48, 48, 10)
    for f, c in enumerate(fr):
        for (a, rad, p0, s) in sp:
            ph = (p0 + f / 10) % 1
            x = 24 + math.cos(a) * rad + math.sin(ph * TAU) * 1.5
            y = 24 + math.sin(a) * rad * .7 - ph * 4
            if ph < .85:
                c.dot(x, y, "M", 1 if ph < .3 else (2 if ph < .6 else 3))
                if s > 1.1:
                    c.dot(x + 1, y, "M", 3); c.dot(x, y + 1, "M", 3)
    return fr


# ================================================================== ARCANE
@effect("magic_circle", "arcane", (64, 32), 16, "마법진", "발밑에 그려지는 마법진 → 빛남 → 사라짐. 시전·소환.", ["arcane", "holy", "dark", "fire"],
        pivot=(32, 16), hit=4, anchor="feet")
def magic_circle_fx():
    return magic_circle(64, 32, 14, 32, 16, 30, sy=.42, mode="once", sides=6, runes=10, seed=141)


@effect("magic_circle_loop", "arcane", (64, 32), 10, "마법진(반복)", "발밑에서 계속 도는 마법진. 채널링·장판.", ["arcane", "holy", "dark", "fire"],
        pivot=(32, 16), hit=-1, anchor="feet", loop=True)
def magic_circle_loop():
    return magic_circle(64, 32, 8, 32, 16, 30, sy=.42, mode="loop", sides=6, runes=10, seed=142)


@effect("arcane_burst", "arcane", (48, 48), 18, "비전 폭발", "보랏빛 섬광 + 분홍 링 + 반짝이.", ["arcane", "mana", "pink"], hit=1)
def arcane_burst():
    return burst(48, 48, 10, flash=6, star=20, star_w=2.2, diag=True, ring=(8, 20), ring_grp="A", sparks=10,
                 spark_kind="star", spark_sp=(1.4, 2.4), sparkles=6, seed=143)


@effect("rune_burst", "arcane", (48, 48), 16, "룬 폭발", "빛나는 룬 문자가 사방으로 튀어나감.", ["arcane", "holy", "fire"], hit=1)
def rune_burst():
    fr = frames_of(48, 48, 12)
    runes = ["rune1", "rune2", "rune3", "rune4"]
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 24, 6), "M", thr=0.05, lo=0, hi=1)
        if f == 1:
            c.put(c.ring(24, 24, 8, 1.6), "M", thr=0.25, lo=0, hi=3)
        if f >= 1:
            k = ease_out((f) / 8)
            for i in range(8):
                a = TAU * i / 8 + .2
                d = 5 + k * 16
                c.icon(runes[i % 4], 24 + math.cos(a) * d, 24 + math.sin(a) * d, dim=max(0, f - 8), outline=True)
    return fr


@effect("star_fall", "arcane", (48, 64), 18, "별똥별", "별 하나가 떨어져 반짝이로 터짐.", ["arcane", "gold", "holy"], pivot=(28, 56), hit=4, anchor="feet")
def star_fall():
    fr = frames_of(48, 64, 13)
    sub = burst(48, 48, 9, flash=4, star=16, star_w=1.8, ring=(6, 16), ring_grp="A", sparks=8, spark_kind="plus", sparkles=5, seed=144)
    for f, c in enumerate(fr):
        if f < 4:
            k = (f + 1) / 4
            hx, hy = 8 + 20 * k, 4 + 40 * k
            h, s = c.seg(hx, hy, hx - 9, hy - 22, 2.2, .3)
            c.put(h, "A", thr=0.15, lo=0)
            c.icon("star", hx, hy)
        else:
            paste(c, sub[f - 4], 28 - 24, 44 - 24)
    return fr


@effect("portal", "arcane", (32, 48), 12, "차원문", "세로로 열린 소용돌이 차원문 (반복). 소환·순간이동.", ["arcane", "dark", "holy"],
        pivot=(16, 24), hit=-1, loop=True)
def portal():
    fr = vortex_loop(32, 48, 8, 16, 24, 15, sy=1.45, arms=3, twist=.3, dark_core=True, seed=145)
    for f, c in enumerate(fr):
        c.put(c.ring(16, 24, 14, 1.2, 1.45), "M", thr=0.3, lo=0, hi=2)
    return fr


@effect("glyph_seal", "arcane", (48, 48), 16, "봉인 문양", "정면에 그려지는 육각 문양이 쾅 찍힘. 봉인·침묵.", ["arcane", "blood", "holy"], hit=6)
def glyph_seal():
    fr = magic_circle(48, 48, 14, 24, 24, 21, sy=1.0, mode="once", sides=6, runes=6, seed=146, inner=.7)
    for f, c in enumerate(fr):
        if f == 6:
            c.put(c.disc(24, 24, 9), "M", thr=0.1, lo=0, hi=2)
            c.put(c.ring(24, 24, 22, 1.5), "M", thr=0.3, lo=0, hi=2)
    return fr
