"""Attack / hit pixel effects (첫 묶음: 공격·타격)."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak

from registry import effect as _effect

TAU = math.tau


def effect(name, cat="attack", **meta):
    meta.setdefault("anchor", "center")
    return _effect(name, cat=cat, **meta)


def rng(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ slash
@effect("slash", size=(64, 64), fps=24, loop=False, pivot=(32, 32), hit=2,
        variants=["steel", "fire", "ice", "dark", "holy"],
        ko="베기", desc="초승달 모양 한 번 베기. 회전·좌우반전으로 방향을 바꿔 쓰세요.")
def fx_slash():
    n = 9
    W, H = 64, 64
    cx, cy, R = 31, 33, 26
    a0, a1 = math.radians(-160), math.radians(55)
    span = a1 - a0
    head = [0.28, 0.66, 0.95, 1, 1, 1, 1, 1, 1]
    tail = [0.0, 0.0, 0.04, 0.22, 0.42, 0.6, 0.76, 0.9, 1.0]
    wmax = [4.0, 7.5, 9.5, 9.0, 7.5, 5.5, 4.0, 2.6, 1.6]
    fade = [1.0, 1.0, 1.0, 0.92, 0.8, 0.66, 0.52, 0.4, 0.3]
    noise = Noise(11)
    r = rng(5)
    sparks = []
    frames = []
    for f in range(n):
        c = Canvas(W, H)
        dx = c.X - cx; dy = c.Y - cy
        rr = np.hypot(dx, dy)
        th = np.arctan2(dy, dx)
        u = ((th - a0) % TAU) / span
        hd, tl = head[f], tail[f]
        s = np.clip((u - tl) / max(hd - tl, 1e-3), 0, 1)
        inside = (u >= tl) & (u <= hd)
        prof = np.clip((s ** 0.85) * ((1 - s) ** 0.22) * 1.55, 0, 1)
        w = wmax[f] * prof
        # main crescent: sharp outer edge, inner edge pulled in by w
        depth = (R + 0.6 - rr) / np.maximum(w, 0.6)
        heat = np.where(inside & (rr <= R + 0.8) & (depth <= 1.0), 1 - depth * 0.8, 0)
        heat *= fade[f] * (0.75 + 0.25 * s)
        if f >= 4:  # break apart toward the tail
            nz = noise(c.X / 3.0 + f * 1.7, c.Y / 3.0)
            heat = np.where(nz < 0.25 + (f - 4) * 0.12 * (1 - s), 0, heat)
        # inner afterimage arc
        R2 = R - 10
        hd2 = max(0.0, hd - 0.12)
        u2ok = (u >= tl + 0.08) & (u <= hd2)
        s2 = np.clip((u - tl) / max(hd2 - tl, 1e-3), 0, 1)
        w2 = wmax[f] * 0.35 * np.sin(np.pi * s2)
        heat2 = np.where(u2ok, np.clip(1 - np.abs(rr - R2) / np.maximum(w2, 0.4), 0, 1), 0) * 0.45 * fade[f]
        c.put(heat2, "M", thr=0.12, lo=2, hi=5)
        c.put(heat, "M", thr=0.1, lo=0, hi=5, gamma=0.8)
        # head glint
        ah = a0 + span * min(hd, 1.0)
        hx, hy = cx + R * math.cos(ah), cy + R * math.sin(ah)
        if f in (1, 2):
            c.put(c.star(hx - 1, hy, 6 + f * 2, 6 + f * 2, 1.4), "M", thr=0.15, lo=0, hi=2)
        # sparks thrown off the edge
        if f in (2, 3, 4):
            for _ in range(4):
                a = a0 + span * r.uniform(tail[f] + 0.1, 1.0)
                px, py = cx + R * math.cos(a), cy + R * math.sin(a)
                tx, ty = -math.sin(a), math.cos(a)  # tangent (sweep direction)
                ox, oy = math.cos(a), math.sin(a)
                sp = r.uniform(1.6, 2.8)
                sparks.append(Particle(px, py, (tx * .7 + ox * .6) * sp, (ty * .7 + oy * .6) * sp, int(r.integers(3, 6)), drag=0.86))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "M", 0.9, int(1 + p.k * 2), int(2 + p.k * 3))
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ slash_x (cross slash)
@effect("slash_x", size=(64, 64), fps=24, loop=False, pivot=(32, 32), hit=3,
        variants=["steel", "blood", "fire", "dark"],
        ko="X자 베기", desc="두 번 엇갈려 베기 + 가운데 섬광. 크리티컬·연속기용.")
def fx_slash_x():
    n = 11
    W, H = 64, 64
    L1 = (9, 11, 55, 53)
    L2 = (55, 11, 9, 53)
    r = rng(8)
    frames = []
    sparks = []
    for f in range(n):
        c = Canvas(W, H)
        def draw(Lx, fh, ft, wm, k):
            h = c.lens(*Lx, wmax=wm, head=fh, tail=ft, curve=0.06 * k, peak=0.62)
            return h
        # first slash
        h1 = [0.55, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1][f]
        t1 = [0, 0, 0, 0, 0.1, 0.3, 0.5, 0.7, 0.85, 1, 1][f]
        w1 = [3.0, 5.0, 4.8, 4.6, 4.0, 3.4, 2.8, 2.0, 1.4, 0, 0][f]
        h2 = [0, 0, 0.55, 1, 1, 1, 1, 1, 1, 1, 1][f]
        t2 = [0, 0, 0, 0, 0.12, 0.28, 0.44, 0.6, 0.76, 0.9, 1][f]
        w2 = [0, 0, 3.0, 5.4, 4.8, 4.0, 3.2, 2.4, 1.6, 1.0, 0][f]
        fd1 = 1.0 if f < 4 else max(0.35, 1 - (f - 3) * 0.12)
        fd2 = 1.0 if f < 5 else max(0.35, 1 - (f - 4) * 0.12)
        if w1 > 0:
            c.put(draw(L1, h1, t1, w1, 1) * fd1, "M", thr=0.08, gamma=0.7)
        if w2 > 0:
            c.put(draw(L2, h2, t2, w2, -1) * fd2, "M", thr=0.08, gamma=0.7)
        # centre burst on the crossing
        if f == 3:
            c.put(c.disc(32, 32, 9), "M", thr=0.05, lo=0, hi=3)
            c.put(c.star(32, 32, 24, 24, 2.2, rot=math.pi / 4), "M", thr=0.12, lo=0, hi=3)
        if f == 4:
            c.put(c.ring(32, 32, 10, 3), "A", thr=0.2)
            c.put(c.star(32, 32, 18, 18, 1.8), "M", thr=0.15, lo=0, hi=3)
            c.put(c.disc(32, 32, 5), "M", thr=0.05, lo=0, hi=2)
        if f == 5:
            c.put(c.ring(32, 32, 15, 2.2), "A", thr=0.3)
            c.put(c.star(32, 32, 10, 10, 1.2), "M", thr=0.2, lo=1, hi=3)
        if f == 6:
            c.put(c.ring(32, 32, 19, 1.4), "A", thr=0.4, lo=2)
        if f == 4:
            for i in range(12):
                a = TAU * i / 12 + r.uniform(-.2, .2)
                sp = r.uniform(2.5, 4.0)
                sparks.append(Particle(32 + math.cos(a) * 9, 32 + math.sin(a) * 9, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(4, 7)), drag=0.82))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "A", 1.0, int(p.k * 2), 3)
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ claw
@effect("claw", size=(48, 48), fps=24, loop=False, pivot=(24, 24), hit=2,
        variants=["blood", "dark", "poison", "steel"],
        ko="할퀴기", desc="세 줄 발톱 자국. 몬스터·야수 공격용.")
def fx_claw():
    n = 9
    W, H = 48, 48
    frames = []
    offs = [-9, 0, 9]
    for f in range(n):
        c = Canvas(W, H)
        for k, o in enumerate(offs):
            ff = f - k * 0.6
            if ff < 0:
                continue
            # perpendicular offset for diagonal (top-right -> bottom-left)
            ox, oy = o * 0.707, o * 0.707
            x0, y0, x1, y1 = 38 + ox, 6 + oy, 10 + ox, 42 + oy
            hd = min(1.0, 0.45 + ff * 0.45)
            tl = max(0.0, (ff - 2.0) * 0.2)
            if tl >= 1:
                continue
            wm = (3.4 if k == 1 else 2.8) * max(0.3, 1 - max(0, ff - 2) * 0.15)
            fade = 1.0 if ff < 2.5 else max(0.35, 1 - (ff - 2.5) * 0.14)
            c.put(c.lens(x0, y0, x1, y1, wm, head=hd, tail=tl, curve=-0.07, peak=0.4) * fade, "M", thr=0.08, gamma=0.75)
        if f == 2:
            c.put(c.star(24, 24, 9, 9, 1.4, rot=math.pi / 4), "M", thr=0.2, lo=0, hi=2)
        if f in (3, 4):
            for i, (sx, sy) in enumerate(((16, 13), (31, 32), (22, 37), (35, 17))):
                c.sparkle(sx + (f - 3) * (1 if i % 2 else -1), sy - (f - 3), 2 - (f - 3), "M", 1 + (f - 3))
        frames.append(c)
    return frames


# ------------------------------------------------------------------ pierce (thrust)
@effect("pierce", size=(64, 32), fps=24, loop=False, pivot=(56, 16), hit=2,
        variants=["steel", "fire", "ice", "holy"],
        ko="찌르기", desc="창·레이피어 찌르기. 기준점이 끝(맞는 곳)이라 대상 위치에 바로 재생. 왼→오른쪽 방향.")
def fx_pierce():
    n = 9
    W, H = 64, 32
    cy = 16
    r = rng(21)
    frames = []
    sparks = []
    for f in range(n):
        c = Canvas(W, H)
        tip = [24, 46, 57, 57, 57, 57, 57, 57, 57][f]
        back = [4, 4, 6, 16, 28, 38, 46, 52, 56][f]
        w = [1.6, 2.6, 3.2, 2.6, 2.0, 1.5, 1.1, 0.8, 0.6][f]
        if tip - back > 1:
            h, s = c.seg(back, cy, tip, cy, w * 0.25, w)
            h = h * (0.55 + 0.45 * np.clip(s, 0, 1))
            c.put(h, "M", thr=0.12, gamma=0.7)
            # pointed tip
            c.put(c.star(tip, cy, 4 + w, w * 0.9, 0.9), "M", thr=0.2, lo=0, hi=2)
        # speed lines
        if 1 <= f <= 5:
            for k, (yy, ln) in enumerate(((cy - 6, 14), (cy + 6, 12), (cy - 10, 8), (cy + 10, 9))):
                x1 = tip - 6 - k * 3 + (f - 1) * 2
                x0 = x1 - ln + (f - 1) * 2
                if x1 > x0:
                    c.line(x0, yy, x1, yy, "M", 4, 2 + (f > 3))
        # impact at tip
        if f == 2:
            c.put(c.disc(57, cy, 5), "M", thr=0.05, lo=0, hi=2)
        if f == 3:
            c.put(c.spiky(57, cy, 4, 11, 8, 0.25), "M", thr=0.08, lo=0, hi=4, gamma=0.8)
            c.put(c.disc(57, cy, 3), "M", thr=0.05, lo=0, hi=0)
        if f == 4:
            c.put(c.ring(57, cy, 9, 1.4), "M", thr=0.3, lo=2, hi=5)
        if f == 3:
            for i in range(9):
                a = r.uniform(-1.1, 1.1)
                sp = r.uniform(2.0, 3.6)
                sparks.append(Particle(57, cy, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(3, 6)), drag=0.8))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "M", 0.9, 1 + int(p.k * 2), 4)
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ hit (basic spark)
@effect("hit", size=(32, 32), fps=24, loop=False, pivot=(16, 16), hit=0,
        variants=["fire", "steel", "ice", "dark", "holy", "poison"],
        ko="타격", desc="가장 기본 타격 불꽃. 맞을 때마다 가볍게.")
def fx_hit():
    n = 7
    W, H = 32, 32
    cx = cy = 16
    r = rng(3)
    frames = []
    sparks = []
    for f in range(n):
        c = Canvas(W, H)
        if f == 0:
            c.put(c.disc(cx, cy, 5), "M", thr=0.05, lo=0, hi=2)
            c.put(c.star(cx, cy, 8, 8, 1.4), "M", thr=0.15, lo=0, hi=2)
        elif f == 1:
            c.put(c.star(cx, cy, 15, 15, 2.8), "M", thr=0.08)
            c.put(c.star(cx, cy, 8, 8, 1.6, rot=math.pi / 4), "M", thr=0.15, lo=1)
            c.put(c.disc(cx, cy, 5.5), "M", thr=0.05, lo=0, hi=2)
        elif f == 2:
            c.put(c.ring(cx, cy, 8, 2.2), "M", thr=0.15, lo=1)
            c.put(c.star(cx, cy, 10, 10, 1.6), "M", thr=0.15, lo=0, hi=3)
            c.put(c.disc(cx, cy, 3), "M", thr=0.05, lo=0, hi=1)
        elif f == 3:
            c.put(c.ring(cx, cy, 11, 1.6), "M", thr=0.25, dither=0.35, lo=2)
            c.put(c.star(cx, cy, 5, 5, 1.0), "M", thr=0.2, lo=1, hi=3)
        elif f == 4:
            c.put(c.ring(cx, cy, 13, 1.1), "M", thr=0.45, dither=0.6, lo=3)
        if f == 2:
            for i in range(8):
                a = TAU * i / 8 + math.pi / 8 + r.uniform(-.25, .25)
                sp = r.uniform(3.2, 4.4)
                sparks.append(Particle(cx + math.cos(a) * 6, cy + math.sin(a) * 6, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(3, 5)), drag=0.78))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "M", 0.9, int(p.k * 3), 2 + int(p.k * 3))
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ hit_heavy
@effect("hit_heavy", size=(64, 64), fps=20, loop=False, pivot=(32, 32), hit=1,
        variants=["fire", "steel", "dark", "earth"],
        ko="강타", desc="묵직한 타격: 톱니 섬광 + 집중선 + 파편. 둔기·주먹·몸통박치기.")
def fx_hit_heavy():
    n = 10
    W, H = 64, 64
    cx = cy = 32
    r = rng(17)
    noise = Noise(4)
    debris, sparks = [], []
    frames = []
    for f in range(n):
        c = Canvas(W, H)
        if f == 0:
            c.put(c.disc(cx, cy, 9), "M", thr=0.04, lo=0, hi=1)
        elif f == 1:
            c.put(c.spiky(cx, cy, 11, 24, 11, 0.1), "M", thr=0.06, gamma=0.7)
            c.put(c.disc(cx, cy, 9), "M", thr=0.05, lo=0, hi=1)
        elif f == 2:
            b = c.spiky(cx, cy, 13, 28, 11, 0.6)
            c.put(b, "M", thr=0.06, gamma=0.9, lo=1)
            c.put(c.disc(cx, cy, 7), "M", thr=0.05, lo=0, hi=1)
            c.put(c.ring(cx, cy, 17, 2.4), "M", thr=0.2, lo=0, hi=2)
        elif f == 3:
            b = c.spiky(cx, cy, 12, 26, 11, 0.6)
            hollow = np.clip(b * 2.2 - 1.0, 0, 1)
            c.put(np.where(b > 0.5, 0, b * 1.6), "M", thr=0.12, lo=1, hi=4)
            c.put(c.ring(cx, cy, 23, 2.0), "M", thr=0.2, lo=1, hi=3)
        elif f == 4:
            c.put(c.ring(cx, cy, 25, 1.5), "M", thr=0.3, lo=2, hi=4)
            c.put(c.disc(cx, cy, 6) * (noise(c.X / 2, c.Y / 2) > .4), "M", thr=0.1, lo=3, hi=5)
        elif f == 5:
            c.put(c.ring(cx, cy, 27, 1.0), "M", thr=0.4, dither=0.5, lo=4, hi=5)
        # speed (focus) lines
        if 2 <= f <= 5:
            for i in range(14):
                a = TAU * i / 14 + 0.21 * (i % 3)
                r0 = 18 + (f - 2) * 4 + (i % 2) * 2
                r1 = min(31, r0 + 9 - (f - 2) * 2)
                if r1 > r0:
                    c.line(cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1, "M", 2 + (f > 3), 4 + (f > 4))
        if f == 2:
            for i in range(9):
                a = r.uniform(0, TAU)
                sp = r.uniform(2.2, 3.6)
                debris.append(Particle(cx + math.cos(a) * 6, cy + math.sin(a) * 6, math.cos(a) * sp, math.sin(a) * sp - 1.2, int(r.integers(5, 8)), g=0.35, drag=0.93, size=int(r.integers(1, 3))))
            for i in range(10):
                a = r.uniform(0, TAU)
                sp = r.uniform(3, 4.5)
                sparks.append(Particle(cx + math.cos(a) * 12, cy + math.sin(a) * 12, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(3, 5)), drag=0.8))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "M", 0.8, 1 + int(p.k * 2), 3 + int(p.k * 2))
                p.step()
        for p in debris:
            if p.alive:
                c.dot(p.x, p.y, "M", 3 + int(p.k * 2.9), p.size)
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ crit
@effect("crit", size=(64, 64), fps=20, loop=False, pivot=(32, 32), hit=1,
        variants=["blood", "holy", "dark"],
        ko="크리티컬", desc="치명타 섬광: 긴 십자 광채 + 방사 광선 + 링 + 반짝이.")
def fx_crit():
    n = 12
    W, H = 64, 64
    cx = cy = 32
    r = rng(30)
    frames = []
    sparkles = [(r.uniform(8, 56), r.uniform(8, 56), int(r.integers(3, 9))) for _ in range(9)]
    sparks = []
    for f in range(n):
        c = Canvas(W, H)
        # rays (accent)
        if 1 <= f <= 6:
            k = [0, 1, 1, 0.85, 0.65, 0.45, 0.3][f]
            rot = 0.08 * f
            for i in range(8):
                a = TAU * i / 8 + rot + math.pi / 8
                r0 = 8 + f
                r1 = r0 + 20 * k
                h, s = c.seg(cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1, 1.8 * k + 0.4, 0.3)
                c.put(h * k, "A", thr=0.25, lo=0 if f < 4 else 1)
        # ring
        if 2 <= f <= 8:
            rr = 8 + (f - 2) * 3.4
            th = max(0.8, 3.0 - (f - 2) * 0.35)
            c.put(c.ring(cx, cy, rr, th), "M", thr=0.25, dither=0.12 * (f - 2), lo=2 if f < 5 else 3)
        # flare
        L = [6, 30, 31, 26, 20, 14, 9, 5, 0, 0, 0, 0][f]
        w = [1.5, 3.2, 2.8, 2.2, 1.7, 1.3, 1.0, 0.8, 0, 0, 0, 0][f]
        if L:
            c.put(c.star(cx, cy, L, L * 0.8, w), "M", thr=0.06, lo=0, hi=3, gamma=0.6)
            c.put(c.star(cx, cy, L * 0.45, L * 0.45, w * 0.8, rot=math.pi / 4), "M", thr=0.15, lo=1, hi=3)
        core = [5, 9, 8, 6, 4.5, 3, 2, 0, 0, 0, 0, 0][f]
        if core:
            c.put(c.disc(cx, cy, core), "M", thr=0.05, lo=0, hi=1)
        # sparkles popping around
        for (sx, sy, t0) in sparkles:
            age = f - t0
            if 0 <= age < 3:
                c.sparkle(sx, sy, [2, 3, 1][age], "A", [0, 0, 1][age])
        if f == 2:
            for i in range(14):
                a = r.uniform(0, TAU); sp = r.uniform(2.5, 4.2)
                sparks.append(Particle(cx + math.cos(a) * 10, cy + math.sin(a) * 10, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(4, 7)), drag=0.84))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "A", 0.8, int(p.k * 2), 3)
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ clash (block / metal)
@effect("clash", size=(32, 32), fps=24, loop=False, pivot=(16, 18), hit=0,
        variants=["steel", "fire", "holy"],
        ko="막기·챙", desc="칼과 칼이 부딪히는 금속 불똥. 막기·패링용.")
def fx_clash():
    n = 8
    W, H = 32, 32
    cx, cy = 16, 18
    r = rng(44)
    frames = []
    sparks = []
    for f in range(n):
        c = Canvas(W, H)
        if f == 0:
            c.put(c.star(cx, cy, 13, 8, 1.8), "M", thr=0.08, lo=0, hi=2)
            c.put(c.disc(cx, cy, 4), "M", thr=0.05, lo=0, hi=0)
        elif f == 1:
            c.put(c.star(cx, cy, 16, 10, 2.0), "M", thr=0.08, lo=0, hi=3)
            c.put(c.star(cx, cy, 6, 6, 1.1, rot=math.pi / 4), "M", thr=0.15, lo=1, hi=3)
            c.put(c.disc(cx, cy, 3.5), "M", thr=0.05, lo=0, hi=0)
        elif f == 2:
            c.put(c.star(cx, cy, 8, 4, 1.0), "M", thr=0.15, lo=1, hi=3)
            c.put(c.ring(cx, cy, 6, 1.2), "M", thr=0.35, dither=0.3, lo=2, hi=4)
        if f == 0:
            for i in range(13):
                a = -math.pi / 2 + r.uniform(-1.4, 1.4)
                sp = r.uniform(2.4, 4.2)
                sparks.append(Particle(cx + math.cos(a) * 4, cy + math.sin(a) * 4, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(4, 8)), g=0.4, drag=0.9))
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "A", 1.0, int(p.k * 2.2), 2 + int(p.k * 1.5))
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ explosion
def _explosion(W, H, n, scale, seed):
    cx, cy = W / 2, H * 0.6
    r = rng(seed)
    noise = Noise(seed + 1)
    noise2 = Noise(seed + 2)
    blobs = [(0.0, 0.0, 17 * scale, 0)]
    for i in range(8):
        a = TAU * i / 8 + r.uniform(-.25, .25)
        d = r.uniform(10, 15) * scale
        blobs.append((math.cos(a) * d, math.sin(a) * d * 0.75 - 3 * scale, r.uniform(8, 12) * scale, r.uniform(0, 1.5)))
    for i in range(3):  # rising top puffs
        blobs.append((r.uniform(-6, 6) * scale, -r.uniform(14, 18) * scale, r.uniform(8, 10) * scale, 1.5 + i * 0.5))
    temp = [1.0, 1.0, 0.95, 0.86, 0.72, 0.58, 0.45, 0.33, 0.22, 0.13, 0.06, 0.0, 0.0, 0.0]
    debris = []
    frames = []
    for f in range(n):
        c = Canvas(W, H)
        tf = f * 13 / (n - 1)  # normalised to the 13-frame timeline
        T = np.interp(tf, range(len(temp)), temp)
        if f == 0:
            c.put(c.star(cx, cy, 18 * scale, 18 * scale, 2.0 * max(scale, .7)), "M", thr=0.1, lo=0, hi=2)
            c.put(c.disc(cx, cy, 10 * scale), "M", thr=0.04, lo=0, hi=1)
            frames.append(c)
            for i in range(int(12 * max(scale, .6))):
                a = r.uniform(0, TAU); sp = r.uniform(2.4, 4.2) * max(scale, .6)
                debris.append(Particle(cx + math.cos(a) * 8 * scale, cy + math.sin(a) * 8 * scale, math.cos(a) * sp, math.sin(a) * sp - 1.6 * scale, int(r.integers(6, 10)), g=0.3 * scale, drag=0.93, size=1 + (r.random() < 0.3 and scale > .7)))
            continue
        D = c.zeros()
        rise = tf * 1.1 * scale
        for (ox, oy, rb, delay) in blobs:
            ft = tf - delay
            if ft <= 0:
                continue
            grow = 1 - math.exp(-ft / 1.8)
            rad = rb * (0.3 + 0.75 * grow) * (1 + 0.035 * max(0, tf - 6))
            bx = cx + ox * (0.55 + 0.5 * grow)
            by = cy + oy * (0.55 + 0.5 * grow) - rise * (1.0 if oy < 0 else 0.6)
            D = np.maximum(D, np.clip(1 - np.hypot(c.X - bx, c.Y - by) / rad, 0, 1))
        nz = noise.fbm(c.X / (6 * scale) + tf * 0.4, c.Y / (6 * scale) + tf * 0.6, 2)
        D = np.clip(D * (0.8 + 0.5 * nz), 0, 1)
        # light from top-left: compare with density a few pixels down-right
        k = max(1, int(round(3 * scale)))
        Ds = np.roll(np.roll(D, -k, 0), -k, 1)
        lit = np.clip((Ds - D) * 3.0 + 0.55, 0, 1)
        centre = np.clip(1 - np.hypot(c.X - cx, c.Y - (cy - rise * 0.8)) / (20 * scale), 0, 1)
        fire = D * T * (0.55 + 0.9 * centre) * (0.8 + 0.4 * lit)
        smoke_thr = 0.06 + max(0, tf - 5.5) * 0.075
        body = D > smoke_thr
        if tf > 7.5:
            holes = noise2(c.X / (3.5 * scale) + tf * .7, c.Y / (3.5 * scale) - tf) < (tf - 7.5) * 0.11
            body &= ~holes
        shade = lit * (1.0 - max(0, tf - 6) * 0.05)
        c.put(np.where(body, 0.05 + shade * 0.95, 0), "S", thr=0.02, lo=0, hi=3)
        c.put(fire, "M", thr=0.2, gamma=0.7)
        if f == 1:
            c.put(c.ring(cx, cy, 15 * scale, 1.8), "M", thr=0.3, lo=0, hi=2)
        if f == 2 and scale > 0.7:
            c.put(c.ring(cx, cy, 23 * scale, 1.3), "M", thr=0.35, lo=2, hi=4)
        for p in debris:
            if p.alive:
                if p.k < 0.45:
                    draw_streak(c, p, "M", 0.6, 1 + int(p.k * 4), 4)
                else:
                    c.dot(p.x, p.y, "M", 3 + int(p.k * 2.9), p.size)
                p.step()
        frames.append(c)
    return frames


@effect("explosion", size=(64, 64), fps=16, loop=False, pivot=(32, 37), hit=1,
        variants=["fire", "dark", "ice", "poison"],
        ko="폭발", desc="불덩이 → 연기로 흩어지는 큰 폭발 + 파편.")
def fx_explosion():
    return _explosion(64, 64, 14, 1.0, 101)


@effect("explosion_small", size=(32, 32), fps=18, loop=False, pivot=(16, 19), hit=1,
        variants=["fire", "dark", "ice", "poison"],
        ko="작은 폭발", desc="투사체 착탄, 작은 터짐.")
def fx_explosion_small():
    return _explosion(32, 32, 10, 0.5, 202)


# ------------------------------------------------------------------ shockwave (ground)
@effect("shockwave", size=(64, 32), fps=20, loop=False, pivot=(32, 18), hit=0, anchor="feet",
        variants=["earth", "steel", "fire"],
        ko="충격파(바닥)", desc="착지·내려찍기 때 바닥에 퍼지는 타원 충격파 + 흙먼지.")
def fx_shockwave():
    n = 9
    W, H = 64, 32
    cx, cy = 32, 18
    r = rng(55)
    frames = []
    dust = []
    for f in range(n):
        c = Canvas(W, H)
        rad = 5 + f * 3.4
        th = max(0.7, 3.2 - f * 0.32)
        if f < 8:
            c.put(c.ring(cx, cy, rad, th, sy=0.36), "M", thr=0.2 + 0.03 * f, lo=0 if f < 2 else (1 if f < 4 else 2))
        if f < 2:
            c.put(c.disc(cx, cy, 8 + f * 4, sy=0.36), "M", thr=0.25, lo=1, hi=3)
        if f == 0:
            c.put(c.star(cx, cy - 1, 10, 6, 1.2), "M", thr=0.2, lo=0, hi=1)
        if f in (1, 2, 3):
            for i in range(7):
                a = r.uniform(0, TAU)
                rr = rad + r.uniform(-1, 1)
                dust.append(Particle(cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.36, math.cos(a) * 0.9, -r.uniform(0.6, 1.3), int(r.integers(4, 7)), g=0.08, drag=0.92, size=int(r.integers(1, 3))))
        for p in dust:
            if p.alive:
                c.dot(p.x, p.y, "S", 0 + int(p.k * 3.5), p.size)
                p.step()
        frames.append(c)
    return frames


# ------------------------------------------------------------------ shock ring (air)
@effect("shock_ring", size=(64, 64), fps=20, loop=False, pivot=(32, 32), hit=0,
        variants=["steel", "fire", "dark", "holy"],
        ko="충격 링", desc="공중에 퍼지는 동그란 충격파. 시전·폭발 보조·버프 시작에.")
def fx_shock_ring():
    n = 8
    W, H = 64, 64
    cx = cy = 32
    frames = []
    for f in range(n):
        c = Canvas(W, H)
        rad = 6 + f * 3.6
        th = max(0.8, 3.6 - f * 0.4)
        c.put(c.ring(cx, cy, rad, th), "M", thr=0.2, dither=0.07 * f, lo=0 if f < 2 else min(3, f // 2))
        c.put(c.ring(cx, cy, rad - 4, th * 0.6) * 0.6, "M", thr=0.3, dither=0.07 * f, lo=2, hi=5, under=True)
        if f == 0:
            c.put(c.disc(cx, cy, 6), "M", thr=0.05, lo=0, hi=1)
        frames.append(c)
    return frames


# ------------------------------------------------------------------ projectiles (loops)
@effect("proj_fire", cat="projectile", anchor="projectile", size=(32, 16), fps=14, loop=True, pivot=(25, 8), hit=-1,
        variants=["fire", "dark", "ice", "poison"],
        ko="불덩이 투사체", desc="반복 재생. 오른쪽으로 날아가는 모양, 기준점 = 머리. 진행 방향으로 회전해 쓰세요.")
def fx_proj_fire():
    n = 6
    W, H = 32, 16
    hx, hy = 25, 8
    noise = Noise(77, gw=24, gh=8)
    frames = []
    for f in range(n):
        c = Canvas(W, H)
        ph = TAU * f / n
        # flame body: teardrop pointing left, scrolling noise (period = n frames)
        dx = c.X - hx; dy = c.Y - hy
        along = np.clip(-dx / 22.0, 0, 1)  # 0 at head -> 1 at tail
        rad = 5.2 * (1 - along) ** 0.8 + 0.6
        nz = noise(c.X / 3.0 + f * 4 / n * 6, c.Y / 3.0)  # gw=24 => period 24 cells = 72px; shift 4 cells/loop
        wob = np.sin(c.X * 0.7 + ph * 1.0) * 1.0 * along
        body = np.where(dx <= 1.5, np.clip(1 - np.abs(dy - wob) / rad, 0, 1), 0)
        body = body * (1 - along * 0.55) * (0.75 + 0.45 * nz)
        head = c.disc(hx, hy, 5.2)
        heat = np.maximum(body, head)
        c.put(heat, "M", thr=0.14, gamma=0.8, dither=0.06)
        c.put(c.disc(hx + 0.5, hy, 2.6), "M", thr=0.05, lo=0, hi=0)
        # embers
        for k in range(3):
            ex = (hx - 10 - ((f * 3 + k * 7) % 14))
            ey = hy + math.sin(ph + k * 2.1) * 4
            c.dot(ex, ey, "M", 2 + k % 2)
        frames.append(c)
    return frames


@effect("proj_orb", cat="projectile", anchor="projectile", size=(32, 16), fps=14, loop=True, pivot=(25, 8), hit=-1,
        variants=["steel", "ice", "dark", "holy", "poison"],
        ko="마법탄 투사체", desc="반복 재생. 빛나는 구슬 + 물결 꼬리. 기준점 = 머리.")
def fx_proj_orb():
    n = 6
    W, H = 32, 16
    hx, hy = 25, 8
    frames = []
    for f in range(n):
        c = Canvas(W, H)
        ph = TAU * f / n
        # shimmering tapered tail
        h, s = c.seg(hx, hy, hx - 21, hy, 3.4, 0.4)
        shimmer = 0.78 + 0.22 * np.sin(c.X * 1.05 + ph * 2)
        c.put(h * (1 - 0.5 * np.clip(s, 0, 1)) * shimmer, "M", thr=0.16, lo=1, hi=5)
        # trailing motes (loop-safe: move 22/n px per frame)
        for k in range(6):
            d = 5 + ((k * 3.7 + f * 22 / n) % 20)
            y = hy + math.sin(k * 2.3 + 0.5) * (1.0 + d * 0.16)
            c.dot(hx - d, y, "M", min(5, 1 + int(d / 5)))
        # orb
        pul = 0.35 * math.sin(ph)
        c.put(c.disc(hx, hy, 5.0 + pul), "M", thr=0.06, lo=0, hi=4, gamma=0.8)
        c.put(c.disc(hx - 0.5, hy - 0.5, 2.0), "M", thr=0.05, lo=0, hi=0)
        # orbiting glint
        ga = ph
        c.sparkle(hx + math.cos(ga) * 5, hy + math.sin(ga) * 5, 1, "M", 0)
        frames.append(c)
    return frames


# ================================================================== more attacks (2차)
from recipes import burst, puffs, puff_layer, ease_out, frames_of, shape as pshape


def _crescent(c, cx, cy, R, a0, a1, head, tail, wmax, fade=1.0, sy=1.0, inner=True, noise=None, f=0, crumble=False):
    span = a1 - a0
    dx = c.X - cx; dy = (c.Y - cy) / sy
    rr = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    u = ((th - a0) % TAU) / span if span > 0 else ((a0 - th) % TAU) / -span
    s = np.clip((u - tail) / max(head - tail, 1e-3), 0, 1)
    inside = (u >= tail) & (u <= head)
    prof = np.clip((s ** 0.85) * ((1 - s) ** 0.22) * 1.55, 0, 1)
    w = wmax * prof
    depth = (R + 0.6 - rr) / np.maximum(w, 0.6)
    heat = np.where(inside & (rr <= R + 0.8) & (depth <= 1.0), 1 - depth * 0.8, 0) * fade * (0.75 + 0.25 * s)
    if crumble and noise is not None:
        nz = noise(c.X / 3.0 + f * 1.7, c.Y / 3.0)
        heat = np.where(nz < 0.3 * (1 - s) + 0.1, 0, heat)
    if inner:
        R2 = R - max(5, R * .38)
        hd2 = max(0.0, head - 0.12)
        s2 = np.clip((u - tail) / max(hd2 - tail, 1e-3), 0, 1)
        ok = (u >= tail + 0.08) & (u <= hd2)
        w2 = wmax * 0.35 * np.sin(np.pi * s2)
        h2 = np.where(ok, np.clip(1 - np.abs(rr - R2) / np.maximum(w2, 0.4), 0, 1), 0) * 0.45 * fade
        c.put(h2, "M", thr=0.12, lo=2, hi=5)
    c.put(heat, "M", thr=0.1, gamma=0.8)


SL_HEAD = [0.3, 0.7, 1, 1, 1, 1, 1, 1]
SL_TAIL = [0, 0, 0.08, 0.3, 0.5, 0.68, 0.84, 1]
SL_W = [4, 7, 8.5, 7.5, 6, 4.5, 3, 1.5]
SL_F = [1, 1, 1, .9, .78, .64, .5, .4]


@effect("slash_double", size=(64, 64), fps=24, pivot=(32, 32), hit=2,
        variants=["steel", "fire", "ice", "dark"], ko="2연 베기", desc="위→아래, 아래→위로 두 번 베기. 연속기 첫 타.")
def fx_slash_double():
    nz = Noise(31)
    fr = frames_of(64, 64, 12)
    for f, c in enumerate(fr):
        if f < 8:
            _crescent(c, 33, 30, 24, math.radians(-150), math.radians(40), SL_HEAD[f], SL_TAIL[f], SL_W[f], SL_F[f], noise=nz, f=f, crumble=f > 4)
        g = f - 4
        if 0 <= g < 8:
            _crescent(c, 31, 36, 24, math.radians(150), math.radians(-40), SL_HEAD[g], SL_TAIL[g], SL_W[g], SL_F[g], noise=nz, f=f, crumble=g > 4)
        if f in (2, 6):
            c.put(c.star(32, 33, 8, 8, 1.3), "M", thr=0.2, lo=0, hi=2)
    return fr


@effect("slash_spin", size=(64, 48), fps=24, pivot=(32, 26), hit=3,
        variants=["steel", "fire", "wind", "dark"], ko="회전 베기", desc="몸을 한 바퀴 도는 베기. 캐릭터 몸 가운데에 재생(뒤쪽 절반은 어둡게).")
def fx_slash_spin():
    nz = Noise(33)
    fr = frames_of(64, 48, 11)
    head = [0.2, 0.45, 0.7, 0.95, 1, 1, 1, 1, 1, 1, 1]
    tail = [0, 0, 0.05, 0.2, 0.4, 0.55, 0.7, 0.8, 0.9, 0.97, 1]
    for f, c in enumerate(fr):
        w = [3, 4.5, 5.5, 6, 5.5, 4.5, 3.5, 2.6, 1.8, 1.2, .8][f]
        _crescent(c, 32, 26, 27, math.radians(-200), math.radians(160), head[f], tail[f], w * 1.7, max(.4, 1 - f * .06), sy=0.42, inner=False, noise=nz, f=f, crumble=f > 6)
        if 2 <= f <= 6:
            for i in range(3):
                a = TAU * (f * .23 + i / 3)
                c.dot(32 + math.cos(a) * 30, 26 + math.sin(a) * 12, "M", 1 + (f > 4))
    return fr


@effect("slash_down", size=(64, 64), fps=22, pivot=(32, 40), hit=3,
        variants=["steel", "fire", "holy", "dark"], ko="내려베기", desc="대검을 위에서 아래로 크게 내려베기 + 바닥 갈라짐·먼지.")
def fx_slash_down():
    nz = Noise(35)
    fr = frames_of(64, 64, 11)
    r = rng(3)
    for f, c in enumerate(fr):
        if f < 8:
            _crescent(c, 20, 34, 26, math.radians(-80), math.radians(80), SL_HEAD[f], SL_TAIL[f], SL_W[f] * 1.2, SL_F[f], noise=nz, f=f, crumble=f > 4)
        if f >= 2:
            k = f - 2
            # ground crack
            for s in (-1, 1):
                L = min(22, 6 + k * 6)
                pts = [(32, 60)]
                for i in range(1, 5):
                    pts.append((32 + s * L * i / 4, 60 + ((i * 3 + (s > 0)) % 3 - 1)))
                for a, b in zip(pts, pts[1:]):
                    c.line(a[0], a[1], b[0], b[1], "M", 1 + min(4, k // 2), 3 + min(2, k // 3))
            if k < 5:
                puff_layer(c, [(32 + s * (6 + k * 3), 58 - k, 2.5 + k * .8) for s in (-1, 1)], "S", dissolve=k * .15, seed=f)
        if f == 3:
            c.put(c.disc(32, 59, 7, .5), "M", thr=0.05, lo=0, hi=2)
            c.put(c.star(32, 58, 16, 5, 1.4), "M", thr=0.15, lo=0, hi=2)
    return fr


@effect("slash_flash", size=(64, 32), fps=24, pivot=(32, 16), hit=3,
        variants=["steel", "blood", "holy", "dark"], ko="일섬", desc="눈에 안 보이게 빠른 가로 일섬 → 잠깐 멈춘 뒤 베인 자리가 터짐.")
def fx_slash_flash():
    fr = frames_of(64, 32, 11)
    r = rng(4)
    sp = []
    for f, c in enumerate(fr):
        if f == 0:
            c.line(2, 16, 62, 16, "M", 0, 0)
            c.line(2, 17, 62, 17, "M", 3, 3)
        elif f == 1:
            c.put(c.lens(1, 16, 63, 16, 2.2, peak=.5), "M", thr=0.08, lo=0, hi=3)
        elif f == 2:
            c.line(6, 16, 58, 16, "M", 2, 2)
        elif f == 3:
            c.put(c.lens(0, 16, 64, 16, 4.5, peak=.5), "M", thr=0.06, lo=0, hi=4, gamma=.7)
            c.put(c.star(32, 16, 18, 10, 1.6), "M", thr=0.15, lo=0, hi=2)
            for i in range(14):
                x = r.uniform(4, 60)
                sp.append(Particle(x, 16, r.uniform(-.6, .6), r.uniform(-2.4, 2.4), int(r.integers(3, 6)), drag=.82))
        elif 4 <= f <= 7:
            k = f - 4
            c.put(c.lens(4 + k * 4, 16, 60 - k * 4, 16, 3.2 - k * .7, peak=.5), "M", thr=0.1, lo=1 + k, hi=5)
        for p in sp:
            if p.alive:
                draw_streak(c, p, "M", 1.0, int(p.k * 3), 4)
                p.step()
    return fr


@effect("combo_hits", size=(48, 48), fps=24, pivot=(24, 24), hit=1,
        variants=["fire", "steel", "electric", "holy"], ko="연타", desc="작은 타격이 여러 군데 연달아 터짐 (다단히트). hit 은 첫 타.")
def fx_combo_hits():
    spots = [(18, 20, 0), (30, 28, 3), (22, 32, 6), (31, 17, 9)]
    sub = burst(32, 32, 6, flash=3.5, star=9, star_w=1.8, ring=(4, 10), sparks=6, spark_sp=(2, 3), seed=8)
    fr = frames_of(48, 48, 15)
    for f, c in enumerate(fr):
        for (x, y, t0) in spots:
            k = f - t0
            if 0 <= k < len(sub):
                src = sub[k].code
                ys, xs = np.nonzero(src)
                ox, oy = int(x - 16), int(y - 16)
                for yy, xx in zip(ys, xs):
                    X_, Y_ = xx + ox, yy + oy
                    if 0 <= X_ < 48 and 0 <= Y_ < 48:
                        c.code[Y_, X_] = src[yy, xx]
    return fr


@effect("punch", size=(48, 48), fps=22, pivot=(24, 24), hit=0,
        variants=["fire", "steel", "gold", "electric"], ko="주먹 타격", desc="만화풍 '퍽!' 톱니 섬광 + 집중선. 맨손·둔기.")
def fx_punch():
    fr = frames_of(48, 48, 8)
    r = rng(12)
    deb = []
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.spiky(24, 24, 8, 17, 9, .2, 1.3), "M", thr=0.04, lo=0, hi=2)
        elif f == 1:
            b = c.spiky(24, 24, 10, 21, 9, .2, 1.3)
            c.put(b, "M", thr=0.04, lo=0, hi=4, gamma=.6)
            c.put(c.spiky(24, 24, 5, 11, 9, .2, 1.3), "M", thr=0.05, lo=0, hi=0)
        elif f == 2:
            b = c.spiky(24, 24, 10, 20, 9, .7, 1.3)
            c.put(np.where(b > .45, 0, b * 1.8), "M", thr=0.1, lo=1, hi=4)
        elif f == 3:
            c.put(c.ring(24, 24, 17, 1.2), "M", thr=0.3, lo=3, hi=5, dither=.3)
        if 1 <= f <= 4:
            for i in range(10):
                a = TAU * i / 10 + .15
                r0 = 14 + f * 2.5; r1 = min(23, r0 + 7 - f)
                if r1 > r0:
                    c.line(24 + math.cos(a) * r0, 24 + math.sin(a) * r0, 24 + math.cos(a) * r1, 24 + math.sin(a) * r1, "M", 1 + f // 2, 4)
        if f == 1:
            for i in range(6):
                a = r.uniform(0, TAU)
                deb.append(Particle(24 + math.cos(a) * 8, 24 + math.sin(a) * 8, math.cos(a) * 2.6, math.sin(a) * 2.6 - 1, 6, g=.3, drag=.93, size=2))
        for p in deb:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size if p.k < .5 else 1)
                p.step()
    return fr


@effect("smash", size=(64, 40), fps=20, pivot=(32, 30), hit=1, anchor="feet",
        variants=["earth", "rock", "fire", "steel"], ko="내려찍기", desc="망치·몸통으로 바닥을 쾅: 방사형 균열 + 튀는 돌 + 흙먼지.")
def fx_smash():
    fr = frames_of(64, 40, 12)
    r = rng(14)
    cracks = [(r.uniform(0, TAU), r.uniform(14, 26)) for _ in range(7)]
    rocks = []
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(32, 30, 10, .4), "M", thr=0.04, lo=0, hi=2)
            c.put(c.star(32, 29, 20, 8, 1.6), "M", thr=0.1, lo=0, hi=2)
        if f >= 1:
            k = min(1, f / 3)
            fade = 0 if f < 7 else (f - 7)
            for (a, L) in cracks:
                pts = [(32, 30)]
                for i in range(1, 4):
                    rr = L * k * i / 3
                    pts.append((32 + math.cos(a + (i % 2) * .15) * rr, 30 + math.sin(a + (i % 2) * .15) * rr * .38))
                for p0, p1 in zip(pts, pts[1:]):
                    c.line(p0[0], p0[1], p1[0], p1[1], "M", min(5, 2 + fade), min(5, 4 + fade // 2))
            if f < 7:
                c.put(c.ring(32, 30, 6 + f * 4, 1.6, .36), "M", thr=0.25 + f * .04, lo=1 + f // 2, hi=5)
        if 1 <= f <= 9:
            k = (f - 1) / 8
            puff_layer(c, [(32 + s * (8 + k * 20), 28 - k * 6, 3 + k * 4) for s in (-1, -.4, .4, 1)], "S", dissolve=max(0, k - .4) * 1.5, seed=f)
        if f == 1:
            for i in range(8):
                a = -math.pi / 2 + r.uniform(-1.2, 1.2)
                rocks.append(Particle(32 + r.uniform(-4, 4), 28, math.cos(a) * 2.2, math.sin(a) * 3.2, int(r.integers(6, 10)), g=.42, drag=.97, size=int(r.integers(1, 3))))
        for p in rocks:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size)
                p.step()
    return fr


@effect("bite", size=(48, 48), fps=20, pivot=(24, 24), hit=3,
        variants=["blood", "dark", "poison", "steel"], ko="물기", desc="위아래 이빨이 콱 닫힘 → 섬광. 짐승·몬스터 공격.")
def fx_bite():
    fr = frames_of(48, 48, 10)
    for f, c in enumerate(fr):
        gap = [18, 14, 8, 1, 1, 2, 4, 7, 10, 14][f]
        fade = 0 if f < 5 else f - 4
        if f < 9:
            from recipes import _tri
            for side in (-1, 1):
                ybase = 24 + side * (gap + 7)
                c.put(c.seg(5, ybase + side * 1.5, 43, ybase + side * 1.5, 2.2)[0], "M", thr=0.1, lo=min(5, 3 + fade // 2), hi=5)
                for i in range(5):
                    x = 10 + i * 7
                    tl = 8 - abs(i - 2) * 1.5
                    _tri(c, x - 3.2, ybase, x + 3.2, ybase, x, ybase - side * tl, "ice")
                if fade:
                    c.code[(c.code > 0) & (c.code < 6) & (np.abs(c.Y - 24) > 0)] += 0
        if f == 3:
            c.put(c.star(24, 24, 18, 6, 1.6), "M", thr=0.12, lo=0, hi=2)
            c.put(c.disc(24, 24, 5), "M", thr=0.05, lo=0, hi=1)
        if f == 4:
            c.put(c.ring(24, 24, 10, 1.5, .6), "M", thr=0.3, lo=2, hi=5)
    return fr


@effect("arrow_hit", size=(32, 32), fps=20, pivot=(18, 16), hit=0,
        variants=["steel", "fire", "ice", "poison"], ko="화살 꽂힘", desc="화살이 박혀 부르르 떨다 사라짐. 화살 투사체 도착점에.")
def fx_arrow_hit():
    fr = frames_of(32, 32, 10)
    for f, c in enumerate(fr):
        wob = [0, 2, -2, 1.5, -1, .6, 0, 0, 0, 0][f]
        if f < 9:
            dim = 0 if f < 6 else f - 5
            tx, ty = 18, 16
            bx, by = 4, 16 + wob
            c.line(bx, by, tx, ty, "A", min(3, 2 + dim // 2), min(3, 1 + dim // 2))
            c.dot(bx, by - 1, "M", min(5, 2 + dim)); c.dot(bx, by + 1, "M", min(5, 2 + dim)); c.dot(bx - 1, by - 2, "M", min(5, 3 + dim)); c.dot(bx - 1, by + 2, "M", min(5, 3 + dim))
        if f == 0:
            c.put(c.star(19, 16, 7, 7, 1.2), "M", thr=0.12, lo=0, hi=2)
        if f in (1, 2):
            for i in range(4):
                a = math.pi * (-.6 + i * .4)
                d = 3 + f * 2
                c.dot(19 + math.cos(a) * d, 16 + math.sin(a) * d, "M", f)
    return fr


@effect("bullet_hit", size=(32, 32), fps=24, pivot=(16, 16), hit=0,
        variants=["fire", "steel", "electric"], ko="총탄 착탄", desc="총알·작은 탄이 맞는 짧은 불꽃 + 연기 한 줌.")
def fx_bullet_hit():
    fr = burst(32, 32, 7, flash=2.5, star=7, star_w=1.2, ring=None, sparks=7, spark_sp=(2.2, 3.4), spark_g=.3, smoke=3, seed=19)
    return fr


@effect("parry", size=(48, 48), fps=22, pivot=(24, 24), hit=0,
        variants=["gold", "steel", "holy"], ko="완벽 패링", desc="타이밍 막기 성공: 금빛 십자 섬광 + 링 2개 + 반짝이.")
def fx_parry():
    fr = burst(48, 48, 10, flash=5, star=22, star_w=2.4, ring=(8, 21), ring_grp="A", sparks=10, spark_kind="streak",
               spark_grp="A", sparkles=6, seed=21)
    for f, c in enumerate(fr):
        if 2 <= f <= 6:
            c.put(c.ring(24, 24, 4 + f * 2.2, 1.0), "M", thr=0.35, lo=1 + f // 2, hi=5)
    return fr


@effect("stab_multi", size=(64, 32), fps=24, pivot=(56, 16), hit=1,
        variants=["steel", "fire", "ice", "holy"], ko="연속 찌르기", desc="빠른 4연속 찌르기. 기준점 = 창끝(맞는 곳).")
def fx_stab_multi():
    fr = frames_of(64, 32, 12)
    lanes = [(16, 0), (11, 2), (21, 4), (15, 6)]
    for f, c in enumerate(fr):
        for (y, t0) in lanes:
            k = f - t0
            if 0 <= k < 4:
                tip = [40, 56, 56, 56][k]
                back = [16, 24, 40, 52][k]
                w = [1.6, 2.4, 1.6, .9][k]
                h, s = c.seg(back, y, tip, y, w * .3, w)
                c.put(h, "M", thr=0.15, lo=0 if k < 2 else 2, hi=5)
                if k == 1:
                    c.put(c.star(57, y, 6, 4, 1.0), "M", thr=0.2, lo=0, hi=2)
                if k == 2:
                    c.put(c.ring(57, y, 3.5, 1.0), "M", thr=0.3, lo=2, hi=4)
    return fr
