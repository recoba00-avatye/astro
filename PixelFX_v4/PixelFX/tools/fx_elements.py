"""Element effects 1: fire, ice, lightning, water, earth, wind."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import (TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs, pillar, spikes, _tri, nova,
                     rain, aura_loop, tick_pop, cloud_loop, vortex_loop, magic_circle, _impact)


# ------------------------------------------------------------------ helpers
def paste(dst, src, ox, oy, under=False):
    ys, xs = np.nonzero(src.code)
    for y, x in zip(ys, xs):
        X, Y = x + int(ox), y + int(oy)
        if 0 <= X < dst.w and 0 <= Y < dst.h and (not under or dst.code[Y, X] == 0):
            dst.code[Y, X] = src.code[y, x]


def convex(c, pts):
    """Mask of a convex polygon (points in order)."""
    m = np.ones((c.h, c.w), bool)
    sgn = None
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    for i in range(n):
        ax, ay = pts[i]; bx, by = pts[(i + 1) % n]
        e = (bx - ax) * (c.Y - ay) - (by - ay) * (c.X - ax)
        m &= (e * s) >= 0
    return m


def shade_fill(c, mask, cx, light=1, dark=3, outline=5, highlight=0, hl_off=-2.0):
    if not mask.any():
        return
    pad = np.pad(mask, 1)
    border = mask & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    vals = np.where(c.X < cx, light, dark)
    if highlight is not None:
        vals = np.where(np.abs(c.X - (cx + hl_off)) < .6, highlight, vals)
    vals = np.where(border, outline, vals)
    c.code[mask] = (1 + vals)[mask]


def flame_field(c, x0, x1, ground, hmax, f, n, nz, taper=True, hvar=None):
    """Rising noise flames between x0..x1 standing on `ground` (loop-safe with gh=8 noise)."""
    t = np.clip((c.X - x0) / max(1, x1 - x0), 0, 1)
    edge = np.sin(np.pi * t) ** .6 if taper else (t >= 0) * (t <= 1) * 1.0
    hh = hmax * edge * (0.75 + 0.5 * (hvar(c.X) if hvar else 0.5))
    up = (ground - c.Y) / np.maximum(hh, 1)
    scroll = f * 32 / n
    v = nz.fbm(c.X / 4.0, (c.Y + scroll) / 4.0, 2)
    heat = np.where((c.X >= x0) & (c.X <= x1) & (c.Y <= ground + 1), (1 - up) * (0.55 + 0.9 * v), 0)
    return np.clip(heat, 0, 1)


def bolt_points(x0, y0, x1, y1, segs, jitter, r):
    pts = [(x0, y0)]
    for i in range(1, segs):
        k = i / segs
        pts.append((x0 + (x1 - x0) * k + r.uniform(-jitter, jitter), y0 + (y1 - y0) * k + r.uniform(-jitter * .3, jitter * .3)))
    pts.append((x1, y1))
    return pts


def draw_bolt(c, pts, core=0, glow=3, thick=True):
    for a, b in zip(pts, pts[1:]):
        if thick:
            c.line(a[0] + 1, a[1], b[0] + 1, b[1], "M", glow, glow)
            c.line(a[0] - 1, a[1], b[0] - 1, b[1], "M", glow + 1 if glow < 5 else 5, glow + 1 if glow < 5 else 5)
        c.line(a[0], a[1], b[0], b[1], "M", core, core)


def tornado(c, cx, ground, h, w0, w1, f, n, arms=3, idx_front=1, idx_back=4, sway=2.0, step=None):
    t = np.clip((ground - c.Y) / h, 0, 1)
    rx = w0 + (w1 - w0) * t ** 1.2
    ox = np.sin(t * 3.2 + TAU * f / n) * sway * t
    u = (c.X - cx - ox) / rx
    inside = (np.abs(u) <= 1) & (c.Y <= ground) & (c.Y >= ground - h)
    a = np.arccos(np.clip(u, -1, 1))
    band = np.cos(arms * (a + t * 6.0) - TAU * f / n * arms)
    heat = np.where(inside, (0.4 + 0.6 * np.clip(band, 0, 1)) * (0.6 + 0.4 * np.abs(u) ** 2) * (0.6 + 0.4 * t), 0)
    c.put(heat, "M", thr=0.2, lo=idx_front, hi=5, gamma=.9)


# ================================================================== FIRE
@effect("fire_pillar", "fire", (32, 80), 16, "불기둥", "땅에서 솟는 불기둥 + 불씨. 대상 발밑에.", ["fire", "dark", "ice"],
        pivot=(16, 76), hit=2, anchor="feet")
def fire_pillar():
    return pillar(32, 80, 13, ground=76, width=8, height=70, rise=3, hold=6, wobble=2.0, taper=.35,
                  particles=12, p_kind="ember", seed=41)


@effect("fire_burst", "fire", (48, 48), 18, "화염 폭발", "화르륵 터지는 불꽃 + 연기 + 위로 튀는 불씨.", ["fire", "dark", "holy"], hit=1)
def fire_burst():
    return burst(48, 48, 10, flash=6, star=20, shape_kind="spiky", spiky_n=9, ring=(8, 20), sparks=10, spark_kind="ember",
                 spark_g=-.15, spark_sp=(1.6, 2.8), spark_life=(5, 9), smoke=6, seed=42)


@effect("flame_ring", "fire", (64, 32), 16, "화염 고리", "발밑에서 퍼지는 불의 고리, 지나간 자리에 작은 불꽃.", ["fire", "dark", "ice"],
        pivot=(32, 18), hit=1, anchor="feet")
def flame_ring():
    fr = nova(64, 32, 11, 32, 18, 29, .4, th=2.6, p_kind="ember", particles=14, seed=43)
    for f, c in enumerate(fr):
        if 2 <= f <= 9:
            rad = 29 * ease_out((f + 1) / (11 * .75))
            for i in range(10):
                a = TAU * i / 10 + .2
                x = 32 + math.cos(a) * rad * .9; y = 18 + math.sin(a) * rad * .9 * .4
                if f < 9:
                    c.icon("flame", x, y - 2, dim=min(3, max(0, f - 5)))
    return fr


@effect("ignite", "fire", (32, 32), 18, "점화", "작은 불이 확 붙는 순간. 화상 시작·불 붙이기.", ["fire", "dark", "holy"], hit=0)
def ignite():
    return tick_pop(32, 32, 8, 16, 20, kind="flame", count=5, sp=(1.0, 1.8), g=-.05, up=-1.5, flash_r=4, seed=44)


@effect("fire_wall", "fire", (64, 40), 14, "불의 벽", "땅을 따라 타오르는 불길 (반복). 장판·벽 스킬.", ["fire", "dark", "ice"],
        pivot=(32, 36), hit=-1, anchor="feet", loop=True)
def fire_wall():
    nz = Noise(45, 32, 8)
    fr = frames_of(64, 40, 8)
    for f, c in enumerate(fr):
        hv = lambda X: np.sin(X * .35) * .5 + .5
        c.put(flame_field(c, 2, 62, 36, 30, f, 8, nz, hvar=hv), "M", thr=0.18, gamma=.75)
        c.put(c.disc(32, 37, 30, .12), "M", thr=0.3, lo=4, hi=5, under=True)
        for k in range(4):
            ph = (f / 8 + k / 4) % 1
            c.dot(8 + k * 15 + math.sin(ph * TAU) * 2, 30 - ph * 28, "M", 1 + int(ph * 4))
    return fr


@effect("embers", "fire", (32, 48), 12, "불씨 오라", "몸 주위로 피어오르는 불씨 (반복). 불 속성 버프·화상.", ["fire", "dark", "holy"],
        pivot=(16, 44), hit=-1, anchor="feet", loop=True)
def embers():
    return aura_loop(32, 48, 12, ground=44, body_w=9, height=38, kind="ember", count=14, base=False, seed=46, sway=1.5)


@effect("fire_breath", "fire", (64, 32), 18, "화염 방사", "입·손에서 앞으로 뿜는 불길. 기준점 = 뿜는 곳(왼쪽), 오른쪽 방향.", ["fire", "dark", "ice"],
        pivot=(4, 16), hit=3, anchor="center")
def fire_breath():
    nz = Noise(47, 32, 16)
    fr = frames_of(64, 32, 14)
    L = [14, 34, 54, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60, 60]
    T = [0, 0, 0, 0, 0, 0, 0, 0, 6, 16, 28, 40, 50, 58]
    for f, c in enumerate(fr):
        d = c.X - 4
        hw = 1.5 + np.clip(d, 0, None) * .3
        v = nz.fbm(c.X / 5.0 - f * 1.4, c.Y / 4.0, 2)
        heat = (1 - np.abs(c.Y - 16) / hw) * (1 - d / max(1, L[f])) * 1.6 * (0.55 + .8 * v)
        heat = np.where((d >= T[f]) & (d <= L[f]), heat, 0)
        c.put(np.clip(heat, 0, 1), "M", thr=0.15, gamma=.7)
        if f < 8:
            c.put(c.disc(5, 16, 3.5), "M", thr=0.05, lo=0, hi=1)
        for k in range(5):
            ph = (f * .13 + k * .21) % 1
            if T[f] < ph * 60 < L[f]:
                c.dot(4 + ph * 60, 16 + math.sin(k * 2.1 + f) * ph * 14, "M", 1 + int(ph * 4))
    return fr


@effect("meteor", "fire", (64, 96), 16, "운석", "하늘에서 불붙은 바위가 떨어져 폭발. 기준점 = 떨어지는 바닥.", ["fire", "dark", "ice"],
        pivot=(40, 86), hit=5, anchor="feet")
def meteor():
    from fx_attack import _explosion
    boom = _explosion(64, 64, 12, 1.0, 303)
    nz = Noise(48)
    fr = frames_of(64, 96, 17)
    sx, sy, ex, ey = 6, -6, 40, 84
    for f, c in enumerate(fr):
        if f < 5:
            k = (f + 1) / 5
            hx = sx + (ex - sx) * k; hy = sy + (ey - sy) * k
            vx, vy = (ex - sx), (ey - sy)
            L = math.hypot(vx, vy); ux, uy = vx / L, vy / L
            tail, s = c.seg(hx, hy, hx - ux * 34, hy - uy * 34, 6.5, .5)
            tail = tail * (0.6 + .6 * nz(c.X / 3 + f, c.Y / 3))
            c.put(tail, "M", thr=0.15, lo=0, hi=5, gamma=.8)
            D = np.clip(1 - np.hypot(c.X - hx, c.Y - hy) / 5.5, 0, 1)
            Ds = np.roll(np.roll(D, -1, 0), -1, 1)
            lit = np.clip((Ds - D) * 3 + .55, 0, 1)
            c.put(np.where(D > .05, .1 + lit * .9, 0), "S", thr=0.02)
            c.put(c.disc(hx + ux * 3, hy + uy * 3, 2.5), "M", thr=0.05, lo=0, hi=1)
            c.put(c.ring(ex, ey, 9, 1.0, .35), "M", thr=0.4, lo=3, hi=5, dither=.3)
        else:
            paste(c, boom[f - 5], ex - 32, ey - 40)
    return fr


@effect("fire_tornado", "fire", (40, 64), 14, "불 회오리", "불로 된 회오리바람 (반복).", ["fire", "dark", "ice"],
        pivot=(20, 60), hit=-1, anchor="feet", loop=True)
def fire_tornado():
    fr = frames_of(40, 64, 8)
    for f, c in enumerate(fr):
        tornado(c, 20, 60, 56, 4, 16, f, 8, arms=3, idx_front=0)
        c.put(c.disc(20, 60, 12, .3), "M", thr=0.3, lo=3, hi=5, under=True)
    return fr


@effect("scorch", "fire", (48, 24), 12, "불바닥", "바닥에 남은 그을음 위로 작은 불꽃이 일렁임 (반복). 화상 장판.", ["fire", "dark", "poison"],
        pivot=(24, 16), hit=-1, anchor="feet", loop=True)
def scorch():
    nz = Noise(49, 32, 8)
    r = rng(49)
    spots = [(r.uniform(8, 40), r.uniform(12, 19), r.uniform(4, 7)) for _ in range(6)]
    fr = frames_of(48, 24, 8)
    for f, c in enumerate(fr):
        c.put(c.disc(24, 16, 21, .32) * (0.6 + .4 * nz(c.X / 3, c.Y / 2)), "S", thr=0.25, lo=2)
        for (x, y, h) in spots:
            c.put(flame_field(c, x - 3, x + 3, y, h, f, 8, nz), "M", thr=0.25, lo=0, hi=5)
    return fr


# ================================================================== ICE
@effect("ice_spike", "ice", (48, 48), 18, "얼음 가시", "땅에서 얼음 가시 세 개가 솟았다 부서짐.", ["ice", "dark", "poison"],
        pivot=(24, 44), hit=1, anchor="feet")
def ice_spike():
    return spikes(48, 48, 12, 44, [(24, 34, 5, 0, 0), (14, 22, 4, 1, -.15), (34, 25, 4, 1, .15)], "ice", seed=51)


@effect("ice_burst", "ice", (48, 48), 20, "얼음 파편", "얼음이 깨지며 파편이 튐.", ["ice", "water", "dark"], hit=1)
def ice_burst():
    return burst(48, 48, 10, flash=5, star=20, star_w=2.0, diag=True, ring=(8, 20), sparks=12, spark_sp=(2.2, 3.6),
                 spark_g=.15, debris=6, debris_g=.3, sparkles=5, seed=52)


@effect("frost_nova", "ice", (96, 48), 16, "서리 폭발", "발밑에서 넓게 퍼지는 냉기 + 얼음 가시 + 눈송이.", ["ice", "water", "dark"],
        pivot=(48, 30), hit=1, anchor="area")
def frost_nova():
    return nova(96, 48, 11, 48, 30, 44, .42, th=3.0, style="jagged", spikes_n=12, p_kind="plus", particles=16, seed=53)


@effect("freeze", "ice", (32, 48), 14, "빙결", "몸이 얼음 덩어리에 갇힘 → 잠시 뒤 깨짐. 대상 발밑에.", ["ice", "water", "arcane"],
        pivot=(16, 45), hit=2, anchor="feet")
def freeze():
    r = rng(54)
    fr = frames_of(32, 48, 14)
    bits = []
    for f, c in enumerate(fr):
        if f < 10:
            hk = ease_out((f + 1) / 3) if f < 3 else 1.0
            top = 45 - 40 * hk
            pts = [(5, 45), (27, 45), (28, max(top + 8, 45 - 30 * hk)), (21, top), (10, top + 2), (4, max(top + 10, 45 - 28 * hk))]
            m = convex(c, pts)
            body = np.where(m, 1, 0)
            shade_fill(c, m, 16, light=1, dark=2, outline=4, highlight=0, hl_off=-6)
            # inner sparkle streak
            if f >= 3:
                c.line(9, top + 8, 13, top + 4, "M", 0, 0)
                ph = (f - 3) / 7
                y = top + 4 + ph * 32
                c.line(7, y, 25, y - 8, "M", 0, 1)
            if f == 2:
                c.put(c.disc(16, 26, 12), "M", thr=0.3, lo=0, hi=1, under=False, mask=m)
        if f == 10:
            for _ in range(14):
                bits.append(Particle(r.uniform(6, 26), r.uniform(8, 44), r.uniform(-2, 2), r.uniform(-2.5, .5), int(r.integers(3, 5)), g=.4, drag=.95, size=int(r.integers(1, 3))))
            c.put(c.disc(16, 26, 12, 1.6), "M", thr=0.1, lo=0, hi=2)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3), p.size)
                p.step()
    return fr


@effect("icicle_drop", "ice", (32, 64), 18, "고드름 낙하", "큰 고드름이 떨어져 꽂히고 산산조각.", ["ice", "water", "dark"],
        pivot=(16, 58), hit=3, anchor="feet")
def icicle_drop():
    r = rng(55)
    fr = frames_of(32, 64, 12)
    bits = []
    for f, c in enumerate(fr):
        if f < 4:
            ty = [16, 34, 50, 58][f]
            _tri(c, 11, ty - 22, 21, ty - 22, 16, ty, "ice")
            c.line(16, ty - 40, 16, ty - 24, "M", 4, 2) if f > 0 else None
        elif f == 4:
            _tri(c, 11, 36, 21, 36, 16, 58, "ice")
            c.put(c.star(16, 57, 12, 5, 1.4), "M", thr=0.12, lo=0, hi=2)
        elif f == 5:
            for _ in range(12):
                a = -math.pi / 2 + r.uniform(-1.3, 1.3)
                bits.append(Particle(16, r.uniform(40, 56), math.cos(a) * r.uniform(1.5, 3), math.sin(a) * r.uniform(1.5, 3), int(r.integers(4, 7)), g=.35, drag=.95, size=int(r.integers(1, 3))))
        if 5 <= f <= 8:
            c.put(c.ring(16, 58, 4 + (f - 5) * 3, 1.0, .4), "M", thr=0.3, lo=1 + (f - 5), hi=5)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3), p.size)
                p.step()
    return fr


@effect("frost_aura", "ice", (32, 48), 10, "냉기 오라", "몸 주위로 눈송이가 내리고 냉기가 서림 (반복). 둔화·빙결 상태.", ["ice", "water", "arcane"],
        pivot=(16, 44), hit=-1, anchor="feet", loop=True)
def frost_aura():
    fr = aura_loop(32, 48, 10, ground=44, body_w=10, height=38, kind="snow", count=6, rise=False, seed=56, sway=2)
    for f, c in enumerate(fr):
        for i in range(8):
            ph = (f / 10 + i / 8) % 1
            c.dot(4 + i * 3.4 + math.sin(ph * TAU) * 1.5, 44 - ph * 10, "M", 2 + int(ph * 3))
    return fr


@effect("blizzard", "ice", (96, 64), 14, "눈보라", "넓은 범위에 눈보라가 몰아침 (반복). 광역 둔화.", ["ice", "water", "smoke"],
        pivot=(48, 56), hit=-1, anchor="area", loop=True)
def blizzard():
    fr = rain(96, 64, 10, ground=56, count=14, kind="flake", angle=.7, fall=40, fall_frames=4, impact="shatter", loop=True, seed=57, spread=80)
    r = rng(58)
    streaks = [(r.uniform(0, 96), r.uniform(4, 56), r.random()) for _ in range(16)]
    for f, c in enumerate(fr):
        for (x, y, p0) in streaks:
            ph = (p0 + f / 10) % 1
            xx = (x + ph * 96) % 96
            c.line(xx, y + ph * 8, xx + 6, y + ph * 8 + 3, "M", 3, 2)
        c.put(c.disc(48, 57, 44, .2), "M", thr=0.35, lo=3, hi=5, under=True, dither=.2)
    return fr


@effect("ice_crystal", "ice", (40, 40), 18, "얼음 결정", "큰 눈꽃 결정이 피어났다 부서짐.", ["ice", "arcane", "holy"], hit=2)
def ice_crystal():
    r = rng(59)
    fr = frames_of(40, 40, 11)
    bits = []
    for f, c in enumerate(fr):
        k = ease_out((f + 1) / 4) if f < 4 else 1.0
        if f < 8:
            L = 16 * k
            rot = f * .05
            for i in range(6):
                a = TAU * i / 6 + rot
                x1 = 20 + math.cos(a) * L; y1 = 20 + math.sin(a) * L
                c.line(20, 20, x1, y1, "M", 1 + (f > 5), 0 + (f > 5))
                for b in (.45, .72):
                    bx = 20 + math.cos(a) * L * b; by = 20 + math.sin(a) * L * b
                    for s in (-1, 1):
                        c.line(bx, by, bx + math.cos(a + s * .9) * 4 * k, by + math.sin(a + s * .9) * 4 * k, "M", 2 + (f > 5), 3)
            c.put(c.disc(20, 20, 3), "M", thr=0.05, lo=0, hi=1)
        if f == 3:
            c.put(c.disc(20, 20, 8), "M", thr=0.2, lo=0, hi=2)
        if f == 8:
            for _ in range(16):
                a = r.uniform(0, TAU); s = r.uniform(1.5, 3)
                bits.append(Particle(20 + math.cos(a) * 6, 20 + math.sin(a) * 6, math.cos(a) * s, math.sin(a) * s, int(r.integers(2, 4)), drag=.85))
        for p in bits:
            if p.alive:
                draw_streak(c, p, "M", .8, 1 + int(p.k * 2), 3)
                p.step()
    return fr


# ================================================================== LIGHTNING
@effect("lightning_strike", "lightning", (32, 96), 20, "낙뢰", "하늘에서 내리치는 번개 + 바닥 섬광. 대상 발밑에.", ["electric", "holy", "dark"],
        pivot=(16, 90), hit=1, anchor="feet")
def lightning_strike():
    fr = frames_of(32, 96, 11)
    for f, c in enumerate(fr):
        r = rng(60 + f // 2)
        if f in (0, 1, 3, 5):
            pts = bolt_points(16 + r.uniform(-4, 4), 0, 16, 90, 10, 5, r)
            draw_bolt(c, pts, 0, 2 if f < 3 else 3)
            for b in range(2):
                i = int(r.integers(2, 7))
                bx, by = pts[i]
                br = bolt_points(bx, by, bx + r.uniform(-12, 12), by + r.uniform(8, 18), 4, 3, r)
                draw_bolt(c, br, 1, 4, thick=False)
        if f in (1, 3):
            c.put(c.disc(16, 90, 9, .45), "M", thr=0.05, lo=0, hi=2)
            c.put(c.star(16, 89, 16, 7, 1.3), "M", thr=0.15, lo=0, hi=2)
        if 2 <= f <= 7:
            c.put(c.ring(16, 90, 5 + f * 1.6, 1.0, .4), "M", thr=0.35, lo=1 + f // 2, hi=5)
            for i in range(3):
                a = -math.pi / 2 + (i - 1) * .9 + f
                x0 = 16 + math.cos(a) * (3 + f); y0 = 89 + math.sin(a) * (2 + f * .4)
                c.line(x0, y0, x0 + math.cos(a) * 3, y0 + math.sin(a) * 2, "M", 2, 3)
    return fr


@effect("zap", "lightning", (32, 32), 22, "감전 타격", "찌릿! 작은 전기 타격 + 갈라지는 불꽃.", ["electric", "arcane", "dark"], hit=0)
def zap():
    fr = burst(32, 32, 7, flash=4, star=10, star_w=1.6, ring=(5, 13), sparks=0, seed=61)
    for f, c in enumerate(fr):
        r = rng(610 + f)
        if f < 5:
            for i in range(4):
                a = r.uniform(0, TAU)
                pts = bolt_points(16, 16, 16 + math.cos(a) * (8 + f * 2), 16 + math.sin(a) * (8 + f * 2), 3, 2, r)
                draw_bolt(c, pts, min(3, f), 4, thick=False)
    return fr


@effect("chain_arc", "lightning", (64, 16), 20, "전기 줄기", "두 대상을 잇는 번개 줄기 (반복). 기준점 = 왼쪽 끝. 길이·방향은 scale·rotation 으로.", ["electric", "arcane", "dark"],
        pivot=(0, 8), hit=-1, anchor="center", loop=True)
def chain_arc():
    fr = frames_of(64, 16, 4)
    for f, c in enumerate(fr):
        r = rng(620 + f)
        pts = bolt_points(0, 8, 63, 8, 9, 4, r)
        pts = [(x, min(14, max(1, y))) for x, y in pts]
        draw_bolt(c, pts, 0, 3)
        c.put(c.disc(1, 8, 2.5), "M", thr=.05, lo=0, hi=1)
        c.put(c.disc(62, 8, 2.5), "M", thr=.05, lo=0, hi=1)
    return fr


@effect("thunder_ball", "lightning", (32, 32), 16, "뇌전구", "지지직거리는 전기 구슬 (반복). 소환체·충전.", ["electric", "arcane", "holy"],
        hit=-1, loop=True)
def thunder_ball():
    fr = frames_of(32, 32, 6)
    for f, c in enumerate(fr):
        r = rng(630 + f)
        c.put(c.disc(16, 16, 7 + .6 * math.sin(f * TAU / 6)), "M", thr=0.05, lo=0, hi=4, gamma=.8)
        c.put(c.ring(16, 16, 9, 1.0), "M", thr=0.4, lo=3, hi=5, dither=.3)
        for i in range(3):
            a = r.uniform(0, TAU)
            pts = bolt_points(16 + math.cos(a) * 5, 16 + math.sin(a) * 5, 16 + math.cos(a) * 14, 16 + math.sin(a) * 14, 3, 2, r)
            draw_bolt(c, pts, 1, 3, thick=False)
    return fr


@effect("static_aura", "lightning", (32, 48), 16, "정전기 오라", "몸 주위로 튀는 전기 (반복). 감전 상태·번개 버프.", ["electric", "arcane", "dark"],
        pivot=(16, 44), hit=-1, anchor="feet", loop=True)
def static_aura():
    fr = aura_loop(32, 48, 8, ground=44, body_w=9, height=36, kind="dot", count=6, base=True, seed=64)
    for f, c in enumerate(fr):
        r = rng(640 + f)
        for i in range(2):
            x = r.uniform(5, 27); y = r.uniform(10, 42)
            pts = bolt_points(x, y, x + r.uniform(-7, 7), y + r.uniform(-8, 8), 3, 2, r)
            draw_bolt(c, pts, 0, 3, thick=False)
    return fr


@effect("thunder_burst", "lightning", (64, 64), 18, "뇌격 폭발", "사방으로 번개가 뻗는 큰 전기 폭발.", ["electric", "holy", "dark"], hit=1)
def thunder_burst():
    fr = burst(64, 64, 10, flash=8, star=26, star_w=2.4, ring=(10, 28), sparks=10, sparkles=4, seed=65)
    for f, c in enumerate(fr):
        r = rng(650 + f // 2)
        if 1 <= f <= 5:
            for i in range(6):
                a = TAU * i / 6 + r.uniform(-.3, .3)
                L = 14 + f * 3
                pts = bolt_points(32 + math.cos(a) * 6, 32 + math.sin(a) * 6, 32 + math.cos(a) * L, 32 + math.sin(a) * L, 4, 3, r)
                draw_bolt(c, pts, min(2, f - 1), 4, thick=f < 4)
    return fr


@effect("electric_field", "lightning", (64, 32), 16, "전기장", "바닥에 깔린 전기장, 번개가 춤춤 (반복). 감전 장판.", ["electric", "arcane", "poison"],
        pivot=(32, 18), hit=-1, anchor="area", loop=True)
def electric_field():
    fr = frames_of(64, 32, 6)
    for f, c in enumerate(fr):
        r = rng(660 + f)
        c.put(c.ring(32, 18, 28, 1.3, .4), "M", thr=0.25, lo=2, hi=4)
        for i in range(4):
            a1 = r.uniform(0, TAU); a2 = a1 + r.uniform(.6, 2)
            p1 = (32 + math.cos(a1) * 26, 18 + math.sin(a1) * 10)
            p2 = (32 + math.cos(a2) * r.uniform(5, 26), 18 + math.sin(a2) * r.uniform(2, 10) - 4)
            draw_bolt(c, bolt_points(*p1, *p2, 4, 3, r), 0, 3, thick=False)
    return fr


# ================================================================== WATER
@effect("splash", "water", (48, 32), 18, "물보라", "철퍽! 물방울 왕관 + 물결.", ["water", "poison", "blood"], pivot=(24, 26), hit=0, anchor="feet")
def splash():
    r = rng(70)
    fr = frames_of(48, 32, 10)
    drops = []
    for f, c in enumerate(fr):
        if f == 0:
            for i in range(14):
                a = -math.pi / 2 + (i - 6.5) * .2
                s = r.uniform(2.2, 3.4)
                drops.append(Particle(24 + math.cos(a) * 4, 25, math.cos(a) * s * 1.2, math.sin(a) * s, int(r.integers(6, 10)), g=.42, drag=.97))
        if f < 8:
            c.put(c.ring(24, 26, 4 + f * 2.4, 1.2, .35), "M", thr=0.3, lo=1 + f // 2, hi=5)
        if f < 3:
            c.put(c.disc(24, 26, 6 - f, .5), "M", thr=0.1, lo=0, hi=2)
        for p in drops:
            if p.alive:
                shape(c, "streak", p.x, p.y, p.k, "M", 0, p.vx * .5, p.vy * .5)
                p.step()
    return fr


@effect("water_burst", "water", (48, 48), 18, "물 폭발", "물덩이가 터져 사방으로 쏟아짐 + 거품.", ["water", "poison", "arcane"], hit=1)
def water_burst():
    fr = burst(48, 48, 11, flash=6, star=0, shape_kind="circle", ring=(8, 20), sparks=14, spark_kind="streak", spark_g=.3,
               spark_sp=(2, 3.4), spark_life=(5, 9), seed=71)
    r = rng(71)
    for f, c in enumerate(fr):
        for i in range(5):
            ph = (f / 11 + i / 5)
            if f > 2:
                shape(c, "bubble", 24 + math.cos(i * 1.3) * 9, 24 - (f - 2) * 2 + math.sin(i) * 6, (f - 2) / 9)
    return fr


@effect("tidal_wave", "water", (96, 48), 16, "해일", "왼쪽에서 오른쪽으로 덮치는 물결 + 물보라. 광역.", ["water", "poison", "dark"],
        pivot=(48, 42), hit=5, anchor="area")
def tidal_wave():
    nz = Noise(72, 32, 8)
    fr = frames_of(96, 48, 14)
    r = rng(72)
    spray = []
    for f, c in enumerate(fr):
        xc = -10 + f * 9
        amp = 30 * min(1, (f + 1) / 4) * (1 if f < 10 else max(0, 1 - (f - 9) * .25))
        if amp > 1:
            Hx = amp * np.exp(-((c.X - xc) / 18.0) ** 2) * (1 + .15 * np.sin(c.X * .3 + f))
            Hx = np.where(c.X > xc, amp * np.exp(-((c.X - xc) / 7.0) ** 2), Hx)
            surf = 42 - Hx
            inside = (c.Y >= surf) & (c.Y <= 43) & (Hx > 1.2)
            depth = (c.Y - surf) / np.maximum(Hx, 1)
            val = np.where(inside, 1 - depth * .8, 0) * (0.85 + .3 * nz(c.X / 4 - f, c.Y / 4))
            c.put(val, "M", thr=0.1, lo=1, hi=5)
            foam = inside & (c.Y - surf < 1.5)
            c.code[foam] = 1
            if f < 11:
                for _ in range(3):
                    spray.append(Particle(xc + 6 + r.uniform(-3, 3), 42 - amp + r.uniform(0, 4), r.uniform(1, 2.5), r.uniform(-2, -.5), int(r.integers(3, 6)), g=.3))
        for p in spray:
            if p.alive:
                c.dot(p.x, p.y, "M", int(p.k * 3))
                p.step()
    return fr


@effect("water_prison", "water", (40, 48), 12, "물방울 감옥", "대상을 감싸는 물방울 구체가 출렁 (반복). 속박·익사.", ["water", "poison", "arcane"],
        pivot=(20, 44), hit=-1, anchor="feet", loop=True)
def water_prison():
    fr = frames_of(40, 48, 8)
    for f, c in enumerate(fr):
        ph = TAU * f / 8
        wob = 1 + .06 * np.sin(np.arctan2(c.Y - 26, c.X - 20) * 3 + ph)
        d = np.hypot((c.X - 20) / 17, (c.Y - 26) / 19) / wob
        rim = np.clip(1 - np.abs(d - .93) / .09, 0, 1)
        c.put(np.clip(1 - d, 0, 1) * .5, "M", thr=0.05, lo=4, hi=5)
        c.put(rim, "M", thr=0.25, lo=1, hi=3)
        c.line(10, 16, 13, 12, "M", 0, 0)
        for i in range(4):
            p2 = (f / 8 + i / 4) % 1
            shape(c, "bubble", 14 + i * 4, 40 - p2 * 26, p2, "M", 1)
    return fr


@effect("whirlpool", "water", (64, 32), 14, "소용돌이", "바닥의 물 소용돌이 (반복). 끌어당기기 장판.", ["water", "dark", "poison"],
        pivot=(32, 16), hit=-1, anchor="area", loop=True)
def whirlpool():
    return vortex_loop(64, 32, 8, 32, 16, 30, sy=.42, arms=3, twist=.25, dark_core=True, seed=74)


@effect("geyser", "water", (32, 72), 16, "물기둥", "땅에서 솟구치는 물기둥 + 물보라.", ["water", "poison", "holy"], pivot=(16, 68), hit=2, anchor="feet")
def geyser():
    fr = pillar(32, 72, 13, ground=68, width=7, height=60, rise=3, hold=5, wobble=1.2, taper=-.2, particles=5, p_kind="drop", seed=75)
    r = rng(75)
    drops = []
    for f, c in enumerate(fr):
        if 3 <= f <= 8:
            for _ in range(2):
                drops.append(Particle(16 + r.uniform(-3, 3), 9, r.uniform(-1.8, 1.8), r.uniform(-1.5, 0), 6, g=.4))
        for p in drops:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3))
                p.step()
    return fr


# ================================================================== EARTH
@effect("rock_spike", "earth", (48, 48), 16, "바위 가시", "땅에서 바위 송곳이 솟았다 무너짐.", ["rock", "earth", "dark"], pivot=(24, 44), hit=1, anchor="feet")
def rock_spike():
    return spikes(48, 48, 12, 44, [(24, 32, 7, 0, 0), (12, 18, 5, 1, -.2), (36, 21, 5, 1, .2)], "rock", seed=81)


@effect("earthquake", "earth", (96, 40), 16, "지진", "넓게 갈라지는 땅 + 튀는 돌 + 흙먼지. 화면 흔들기와 같이 쓰세요.", ["earth", "rock", "fire"],
        pivot=(48, 28), hit=1, anchor="area", tags=["shake"])
def earthquake():
    r = rng(82)
    fr = frames_of(96, 40, 14)
    cracks = [(r.uniform(0, TAU), r.uniform(25, 46)) for _ in range(9)]
    rocks = []
    for f, c in enumerate(fr):
        k = min(1, (f + 1) / 5)
        fade = max(0, f - 9)
        for (a, L) in cracks:
            pts = [(48, 28)]
            for i in range(1, 6):
                rr = L * k * i / 5
                pts.append((48 + math.cos(a + math.sin(i * 2.3) * .25) * rr, 28 + math.sin(a + math.sin(i * 2.3) * .25) * rr * .36))
            for p0, p1 in zip(pts, pts[1:]):
                c.line(p0[0], p0[1], p1[0], p1[1], "M", min(5, 3 + fade // 2), 5)
                c.line(p0[0], p0[1] - 1, p1[0], p1[1] - 1, "M", min(5, 1 + fade), min(5, 2 + fade))
        if f < 10 and f % 2 == 0:
            for _ in range(4):
                rocks.append(Particle(r.uniform(10, 86), r.uniform(18, 34), r.uniform(-.6, .6), r.uniform(-3, -1.5), int(r.integers(4, 7)), g=.5, size=int(r.integers(1, 3))))
        for p in rocks:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size)
                p.step()
        if 1 <= f <= 12:
            kk = f / 12
            puff_layer(c, [(48 + s * 36 * kk, 26 - kk * 6, 3 + kk * 5) for s in (-1, -.5, 0, .5, 1)], "S", dissolve=max(0, kk - .4) * 1.5, seed=f)
    return fr


@effect("rock_fall", "earth", (32, 64), 18, "낙석", "바위가 떨어져 쾅 + 파편·먼지.", ["rock", "earth", "ice"], pivot=(16, 58), hit=3, anchor="feet")
def rock_fall():
    nz = Noise(83)
    r = rng(83)
    fr = frames_of(32, 64, 12)
    bits = []
    for f, c in enumerate(fr):
        if f < 4:
            y = [12, 28, 44, 52][f]
            D = np.clip(1 - np.hypot(c.X - 16, c.Y - y) / 7.5, 0, 1) * (0.8 + .4 * nz(c.X * .5, c.Y * .5))
            Ds = np.roll(np.roll(D, -1, 0), -1, 1)
            lit = np.clip((Ds - D) * 3 + .55, 0, 1)
            c.put(np.where(D > .12, .1 + lit * .9, 0), "M", thr=0.02, lo=1, hi=5)
            if f > 0:
                for s in (-1, 1):
                    c.line(16 + s * 4, y - 9, 16 + s * 4, y - 16, "M", 4, 5)
        if f == 3:
            for _ in range(12):
                a = -math.pi / 2 + r.uniform(-1.4, 1.4)
                bits.append(Particle(16, 56, math.cos(a) * r.uniform(1.5, 3), math.sin(a) * r.uniform(1.5, 3.2), int(r.integers(5, 8)), g=.4, size=int(r.integers(1, 3))))
        if f >= 3:
            k = (f - 3) / 8
            puff_layer(c, [(16 + s * (4 + k * 10), 56 - k * 6, 3 + k * 3) for s in (-1, 0, 1)], "S", dissolve=max(0, k - .35) * 1.5, seed=f)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size)
                p.step()
    return fr


@effect("dust_cloud", "earth", (48, 32), 14, "흙먼지", "뭉게뭉게 피어오르는 흙먼지.", ["earth", "rock", "smoke"], pivot=(24, 26), hit=0, anchor="feet")
def dust_cloud():
    return puffs(48, 32, 10, 24, 24, count=7, spread=16, rise=.6, r0=3, r1=7, seed=84, flash=False)


@effect("sand_storm", "earth", (64, 48), 14, "모래 폭풍", "모래 바람이 소용돌이침 (반복). 광역 시야 방해.", ["earth", "rock", "wind"],
        pivot=(32, 42), hit=-1, anchor="area", loop=True)
def sand_storm():
    fr = cloud_loop(64, 48, 8, 32, 28, 28, 16, grp="S", bubbles=0, seed=85, dens=.9)
    r = rng(85)
    st = [(r.uniform(0, 64), r.uniform(8, 44), r.random()) for _ in range(14)]
    for f, c in enumerate(fr):
        for (x, y, p0) in st:
            ph = (p0 + f / 8) % 1
            xx = (x + ph * 64) % 64
            c.line(xx, y, xx + 5, y - 1, "M", 2, 3)
    return fr


@effect("stone_wall", "earth", (48, 40), 16, "돌벽", "땅에서 돌벽이 솟아 막았다가 무너짐. 방어 스킬.", ["rock", "earth", "ice"], pivot=(24, 36), hit=1, anchor="feet")
def stone_wall():
    r = rng(86)
    fr = frames_of(48, 40, 13)
    bits = []
    for f, c in enumerate(fr):
        if f < 9:
            hk = ease_out((f + 1) / 3) if f < 3 else 1.0
            top = 36 - 30 * hk
            m = (c.X >= 6) & (c.X <= 42) & (c.Y >= top) & (c.Y <= 36)
            shade_fill(c, m, 30, light=2, dark=3, outline=5, highlight=None)
            for yy in range(int(top) + 5, 36, 5):
                c.line(7, yy, 41, yy, "M", 4, 4)
                off = 0 if (yy // 5) % 2 else 5
                for xx in range(7 + off, 41, 10):
                    c.line(xx, yy, xx, min(35, yy + 4), "M", 4, 4)
            c.line(7, top + 1, 41, top + 1, "M", 1, 1)
        if f < 3:
            puff_layer(c, [(4 + f, 34, 3 + f), (44 - f, 34, 3 + f)], "S", seed=f)
        if f == 9:
            for _ in range(16):
                bits.append(Particle(r.uniform(8, 40), r.uniform(8, 34), r.uniform(-1.4, 1.4), r.uniform(-2, 0), int(r.integers(4, 7)), g=.45, size=int(r.integers(1, 3))))
        if f >= 9:
            puff_layer(c, [(14 + (f - 9) * 2, 32, 4), (34 - (f - 9) * 2, 32, 4)], "S", dissolve=(f - 9) * .2, seed=f)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size)
                p.step()
    return fr


# ================================================================== WIND
@effect("wind_slash", "wind", (48, 32), 22, "바람 칼날", "얇은 초승달 바람 칼날 + 바람 줄기.", ["wind", "steel", "dark"], hit=2)
def wind_slash():
    from fx_attack import _crescent
    nz = Noise(91)
    fr = frames_of(48, 32, 9)
    head = [.35, .75, 1, 1, 1, 1, 1, 1, 1]; tail = [0, 0, .1, .3, .5, .66, .8, .92, 1]
    for f, c in enumerate(fr):
        _crescent(c, 18, 16, 20, math.radians(-70), math.radians(70), head[f], tail[f], [2, 3.5, 4, 3.5, 3, 2.4, 1.8, 1.2, .8][f], 1, sy=.7, inner=False, noise=nz, f=f, crumble=f > 4)
        if 1 <= f <= 6:
            for j, y in enumerate((8, 16, 24)):
                x0 = 4 + f * 3 + j * 2
                c.line(x0, y, x0 + 9 - f, y, "M", 2 + f // 3, 4)
    return fr


@effect("tornado", "wind", (40, 64), 14, "회오리", "바람 회오리 + 날리는 나뭇잎 (반복).", ["wind", "earth", "dark"], pivot=(20, 60), hit=-1, anchor="feet", loop=True)
def tornado_fx():
    fr = frames_of(40, 64, 8)
    for f, c in enumerate(fr):
        tornado(c, 20, 60, 56, 3, 15, f, 8, arms=3, idx_front=1, idx_back=3)
        for i in range(3):
            a = TAU * (f / 8 + i / 3)
            y = 50 - i * 16
            x = 20 + math.cos(a) * (6 + i * 4)
            if math.sin(a) > -.3:
                c.icon("leaf", x, y, dim=0 if math.sin(a) > 0 else 1, flip=i % 2 == 1)
        c.put(c.ring(20, 60, 10, 1.0, .3), "S", thr=0.3, lo=1, under=True)
    return fr


@effect("gust", "wind", (64, 32), 20, "돌풍", "말려 들어가는 바람 줄기가 오른쪽으로 휙. 밀쳐내기.", ["wind", "smoke", "ice"], hit=2)
def gust():
    fr = frames_of(64, 32, 10)
    lanes = [(9, 0, 1.0), (16, 1, 1.3), (23, 2, .9), (13, 3, .7), (20, 4, 1.1)]
    for f, c in enumerate(fr):
        for (y, t0, sc) in lanes:
            k = f - t0
            if 0 <= k < 6:
                head = 10 + k * 10
                tail = max(0, head - 26)
                for x in range(int(tail), int(min(63, head))):
                    yy = y + math.sin((x - head) * .25) * 1.2
                    c.dot(x, yy, "M", min(5, 1 + int((head - x) / 6) + max(0, k - 3)))
                if 1 <= k <= 4:
                    cx, cy = head - 4, y - 3
                    for j in range(9):
                        a = j * .7
                        rr = 3 - j * .3
                        c.dot(cx + math.cos(a) * rr, cy + math.sin(a) * rr, "M", min(5, 1 + k // 2))
    return fr


@effect("wind_ring", "wind", (48, 64), 16, "바람 고리", "몸을 감싸며 올라가는 바람 고리. 회피·속도 버프.", ["wind", "holy", "ice"], pivot=(24, 58), hit=-1, anchor="feet")
def wind_ring():
    fr = frames_of(48, 64, 12)
    for f, c in enumerate(fr):
        for i in range(3):
            k = (f - i * 2) / 8
            if 0 <= k <= 1:
                y = 58 - k * 46
                rx = 14 + k * 6
                th = max(2.2, 3.2 - k)
                c.put(c.ring(24, y, rx, th, .3), "M", thr=0.3, lo=0 if k < .4 else (2 if k < .8 else 4), hi=5)
                a = TAU * k * 1.5
                c.dot(24 + math.cos(a) * rx, y + math.sin(a) * rx * .3, "M", 0)
    return fr


@effect("leaf_storm", "wind", (64, 48), 12, "꽃잎 바람", "나뭇잎·꽃잎이 회오리치며 날림 (반복).", ["nature", "wind", "pink"], hit=-1, loop=True)
def leaf_storm():
    r = rng(95)
    items = [(r.random(), r.uniform(8, 26), r.uniform(-.4, .4), r.integers(0, 2)) for _ in range(12)]
    fr = frames_of(64, 48, 12)
    for f, c in enumerate(fr):
        for (p0, rad, tilt, kind) in items:
            a = TAU * (p0 + f / 12)
            x = 32 + math.cos(a) * rad; y = 24 + math.sin(a) * rad * .45 + tilt * rad * math.cos(a)
            front = math.sin(a) > 0
            if kind == 0:
                c.icon("leaf", x, y, dim=0 if front else 2, flip=f % 2 == 0)
            else:
                c.icon("flower", x, y, dim=0 if front else 2)
        for j in range(3):
            a0 = TAU * (f / 12 + j / 3)
            for t in range(6):
                a = a0 + t * .15
                c.dot(32 + math.cos(a) * 22, 24 + math.sin(a) * 9, "M", 2 + t // 2)
    return fr
