"""Shared building blocks for the v4 effect packs (weapons, elements, UI).

Everything returns a list of Canvas frames (or draws into one canvas) using the same palette groups
as recipes.py: M = main ramp 0..5, S = smoke 0..3, A = accent 0..3.
"""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak, GROUPS
from recipes import TAU, rng, ease_out, frames_of, shape, burst, puff_layer, nova, tick_pop
from fx_attack import _crescent


def ease_in(t):
    t = min(1.0, max(0.0, t))
    return t * t


def sched(n, vals):
    """Resample a short keyframe list onto n frames (nearest)."""
    m = len(vals)
    return [vals[min(m - 1, int(i * m / n))] for i in range(n)]


def dim(c, d):
    """Darken every M/A/S pixel by d ramp steps (fade-outs)."""
    if d <= 0:
        return
    for g, (base, n) in GROUPS.items():
        m = (c.code >= base) & (c.code < base + n)
        c.code[m] = np.minimum(c.code[m] + d, base + n - 1)


def paste(dst, src, ox, oy):
    ox, oy = int(round(ox)), int(round(oy))
    h, w = src.code.shape
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(dst.w, ox + w), min(dst.h, oy + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = src.code[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    d = dst.code[y0:y1, x0:x1]
    d[s > 0] = s[s > 0]


def stamp(dst, frames, x, y, t, pivot):
    t = int(math.floor(t))
    if 0 <= t < len(frames):
        paste(dst, frames[t], x - pivot[0], y - pivot[1])


def radial_lines(c, cx, cy, r0, r1, n, rot=0.0, grp="M", i0=1, i1=4, sy=1.0, skip=0):
    for i in range(n):
        if skip and i % skip == 0:
            continue
        a = rot + TAU * i / n
        c.line(cx + math.cos(a) * r0, cy + math.sin(a) * r0 * sy, cx + math.cos(a) * r1, cy + math.sin(a) * r1 * sy, grp, i0, i1)


def rrect_sd(c, cx, cy, w, h, r):
    qx = np.abs(c.X - cx) - (w / 2 - r)
    qy = np.abs(c.Y - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def rrect_ring(c, cx, cy, w, h, r, th):
    return np.clip(1 - np.abs(rrect_sd(c, cx, cy, w, h, r)) / max(th, 1e-3), 0, 1)


def rrect_fill(c, cx, cy, w, h, r):
    return np.clip(-rrect_sd(c, cx, cy, w, h, r) / max(1.0, min(w, h) / 2), 0, 1)


def poly(c, pts):
    """Filled polygon mask (convex or not) -> 0/1 heat."""
    X, Y = c.X, c.Y
    inside = np.zeros(X.shape, bool)
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        cond = ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / ((y1 - y0) or 1e-9) + x0)
        inside ^= cond
    return inside.astype(float)


def rot_pts(pts, cx, cy, a, sx=1.0, sy=1.0):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x * ca - y * sa) * sx, cy + (x * sa + y * ca) * sy) for x, y in pts]


def shaded(c, mask, lo=1, hi=5, light=(-1, -1)):
    """Fill a 0/1 mask with a lit bevel: top-left bright, bottom-right dark, dark outline."""
    m = mask > 0.5
    if not m.any():
        return
    sh = np.roll(np.roll(m, light[1], 0), light[0], 1)
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    base, n = GROUPS["M"]
    mid = (lo + hi) // 2
    code = np.where(sh & m, mid + 1, mid)
    code = np.where(m & ~np.roll(np.roll(m, -light[1], 0), -light[0], 1), lo, code)
    code = np.where(edge, hi, code)
    c.code[m] = (base + np.minimum(code, n - 1))[m]


# ================================================================== weapon motions
def sweep(W, H, n=9, cx=None, cy=None, R=24, a0=-2.6, a1=0.6, sy=1.0, wmax=7, inner=True, crumble=True, sparks=0,
          seed=1, flip=False, spark_kind="streak", delay=0):
    """A crescent swing (sword, axe, scythe...). a0 -> a1 in radians (screen coords, y down)."""
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    nz = Noise(seed)
    r = rng(seed)
    head = sched(n - delay, [0.3, 0.7, 1, 1, 1, 1, 1, 1])
    tail = sched(n - delay, [0, 0, 0.08, 0.3, 0.5, 0.68, 0.84, 1])
    wl = sched(n - delay, [.55, .85, 1, .9, .72, .55, .38, .2])
    fl = sched(n - delay, [1, 1, 1, .9, .78, .64, .5, .4])
    fr = frames_of(W, H, n)
    parts = []
    for f, c in enumerate(fr):
        g = f - delay
        if g < 0:
            continue
        if flip:
            _crescent(c, cx, cy, R, a1, a0, head[g], tail[g], wmax * wl[g], fl[g], sy=sy, inner=inner, noise=nz, f=g, crumble=crumble and g > n * .55)
        else:
            _crescent(c, cx, cy, R, a0, a1, head[g], tail[g], wmax * wl[g], fl[g], sy=sy, inner=inner, noise=nz, f=g, crumble=crumble and g > n * .55)
        if sparks and g == 2:
            a = a1 if not flip else a0
            ex, ey = cx + math.cos(a) * R, cy + math.sin(a) * R * sy
            for _ in range(sparks):
                b = a + (math.pi / 2 if not flip else -math.pi / 2) + r.uniform(-.8, .8)
                sp = r.uniform(1.6, 3.0)
                parts.append(Particle(ex, ey, math.cos(b) * sp, math.sin(b) * sp, int(r.integers(3, 6)), drag=.82))
        for p in parts:
            if p.alive:
                shape(c, spark_kind, p.x, p.y, p.k, "M", 1, p.vx, p.vy)
                p.step()
    return fr


def thrust(W, H, n=9, y=None, x0=4, x1=None, w=3.0, count=1, gap=2, ys=None, ring=True, seed=21, lines=True, tip_r=9,
           tip_grp="M", wave=False):
    """Straight stab(s) to the right. count>1 = rapid multi-stab at different heights (ys)."""
    y = H / 2 if y is None else y
    x1 = W - 6 if x1 is None else x1
    ys = ys or [y]
    r = rng(seed)
    fr = frames_of(W, H, n)
    sparks = []
    L = x1 - x0
    for f, c in enumerate(fr):
        for i in range(count):
            t = f - i * gap
            yy = ys[i % len(ys)]
            if t < 0 or t > 6:
                continue
            tip = x0 + L * [.35, .8, 1, 1, 1, 1, 1][t]
            back = x0 + L * [0, 0, .05, .25, .5, .7, .88][t]
            ww = w * [.6, .9, 1, .85, .65, .45, .3][t]
            if tip - back > 1:
                h, s = c.seg(back, yy, tip, yy, ww * .25, ww)
                c.put(h * (0.55 + 0.45 * np.clip(s, 0, 1)), "M", thr=0.12, gamma=0.7)
                c.put(c.star(tip, yy, 3 + ww, ww * .9, .9), "M", thr=0.2, lo=0, hi=2)
            if lines and 1 <= t <= 4:
                for k, (dy, ln) in enumerate(((-5, 12), (5, 10), (-8, 7))):
                    xe = tip - 6 - k * 3
                    c.line(xe - ln, yy + dy, xe, yy + dy, "M", 4, 2 + (t > 2))
            if t == 2:
                c.put(c.disc(x1, yy, 4), "M", thr=0.05, lo=0, hi=2)
            if t == 3 and ring:
                c.put(c.spiky(x1, yy, 3, tip_r, 8, .25), tip_grp, thr=0.08, lo=0, hi=4 if tip_grp == "M" else 3, gamma=.8)
                for _ in range(5):
                    a = r.uniform(-1.1, 1.1); sp = r.uniform(1.8, 3.2)
                    sparks.append(Particle(x1, yy, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(3, 6)), drag=.8))
            if t == 4 and ring:
                c.put(c.ring(x1, yy, tip_r * .8, 1.3), "M", thr=0.3, lo=2, hi=5)
            if wave and 3 <= t <= 6:
                xx = x1 + (t - 3) * 6
                c.put(c.ring(xx - 6, yy, 7, 1.2, sy=2.2) * (c.X > xx - 6), "M", thr=0.3, lo=1 + (t - 3), hi=5)
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "M", .9, 1 + int(p.k * 2), 4)
                p.step()
    return fr


def smash(W, H, n=12, cx=None, gy=None, power=1.0, arc=True, cracks=7, seed=14, rocks=8, dust=True, ring_grp="M"):
    """Heavy overhead blow: falling arc, flash on ground, cracks, rocks and dust."""
    cx = W / 2 if cx is None else cx
    gy = H - 8 if gy is None else gy
    r = rng(seed)
    nz = Noise(seed)
    cr = [(r.uniform(0, TAU), r.uniform(14, 26) * power) for _ in range(cracks)]
    deb = []
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        if arc and f < 3:
            _crescent(c, cx + 2, gy - 20 * power, 20 * power, -2.4, .2, [.5, 1, 1][f], [0, .2, .6][f], 6 * power, 1, sy=1, inner=True, noise=nz, f=f)
        g = f - 2
        if g < 0:
            continue
        if g == 0:
            c.put(c.disc(cx, gy, 10 * power, .4), "M", thr=0.04, lo=0, hi=2)
            c.put(c.star(cx, gy - 1, 20 * power, 8 * power, 1.6), "M", thr=0.1, lo=0, hi=2)
        if g >= 1:
            k = min(1, g / 3)
            fade = 0 if g < 6 else (g - 6)
            for (a, L) in cr:
                pts = [(cx, gy)]
                for i in range(1, 4):
                    rr = L * k * i / 3
                    pts.append((cx + math.cos(a + (i % 2) * .15) * rr, gy + math.sin(a + (i % 2) * .15) * rr * .38))
                for p0, p1 in zip(pts, pts[1:]):
                    c.line(p0[0], p0[1], p1[0], p1[1], "M", min(5, 2 + fade), min(5, 4 + fade // 2))
            if g < 6:
                c.put(c.ring(cx, gy, 6 + g * 4 * power, 1.6, .36), ring_grp, thr=0.25 + g * .04, lo=(1 + g // 2) if ring_grp == "M" else min(3, g // 2), hi=5 if ring_grp == "M" else 3)
        if dust and 1 <= g <= n - 4:
            k = (g - 1) / max(1, n - 5)
            puff_layer(c, [(cx + s * (8 + k * 20) * power, gy - 2 - k * 6, 3 + k * 4) for s in (-1, -.4, .4, 1)], "S", dissolve=max(0, k - .4) * 1.5, seed=f)
        if g == 1:
            for i in range(rocks):
                a = -math.pi / 2 + r.uniform(-1.2, 1.2)
                deb.append(Particle(cx + r.uniform(-4, 4), gy - 2, math.cos(a) * 2.2 * power, math.sin(a) * 3.2 * power, int(r.integers(6, 10)), g=.42, drag=.97, size=int(r.integers(1, 3))))
        for p in deb:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3), p.size)
                p.step()
    return fr


def whip(W, H, n=10, x0=4, y0=None, length=None, waves=1.5, amp=6, snap=True, thick=1.6, seed=5, chain=False, hook=False, droop=0.0):
    """A lash that unrolls to the right with a travelling wave, cracks at the tip, then slackens."""
    y0 = H / 2 if y0 is None else y0
    length = (W - 10) if length is None else length
    r = rng(seed)
    fr = frames_of(W, H, n)
    sparks = []
    for f, c in enumerate(fr):
        ext = ease_out(min(1, (f + 1) / 4))
        fade = max(0, f - 5)
        ampk = amp * (1 - min(1, f / 4)) + (1.2 if f >= 4 else 0) + droop * max(0, f - 4)
        pts = []
        N = 26
        for i in range(N + 1):
            s = i / N
            x = x0 + length * ext * s
            y = y0 + math.sin(s * waves * TAU - f * 1.4) * ampk * s + droop * max(0, f - 4) * s * s * 2
            pts.append((x, y))
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            s = i / N
            idx = min(5, int(1 + s * 2 + fade))
            if chain:
                if i % 2 == 0:
                    c.dot(a[0], a[1], "M", min(5, idx - 1)); c.dot(a[0] + 1, a[1], "M", min(5, idx + 1))
            else:
                c.line(a[0], a[1], b[0], b[1], "M", idx, idx)
                if thick > 1.2 and s < .6:
                    c.line(a[0], a[1] + 1, b[0], b[1] + 1, "M", min(5, idx + 2), min(5, idx + 2))
        tx, ty = pts[-1]
        if hook:
            c.put(c.ring(tx - 3, ty + 2, 4, 1.2) * (c.X > tx - 3), "M", thr=0.25, lo=0, hi=3)
        if snap and f == 3:
            c.put(c.star(tx, ty, 8, 8, 1.4, .4), "M", thr=0.1, lo=0, hi=2)
            for _ in range(6):
                a = r.uniform(0, TAU); sp = r.uniform(1.5, 3)
                sparks.append(Particle(tx, ty, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(3, 5)), drag=.8))
        if snap and f == 4:
            c.put(c.ring(tx, ty, 6, 1.2), "M", thr=0.3, lo=2, hi=5)
        for p in sparks:
            if p.alive:
                draw_streak(c, p, "M", .8, 1 + int(p.k * 2), 4)
                p.step()
    return fr


def spinner(W, H, n, kind, cx=None, cy=None, size=6, blur=True, trail=0):
    """Rotating thrown weapon (loop). kind: shuriken4 / shuriken6 / kunai / boomerang / chakram / axe / dagger / sickle / star"""
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        a = TAU * f / n
        if trail:
            for i in range(1, 6):
                c.dot(cx - i * 3 - 2, cy + math.sin(i + f) * .6, "M", min(5, 2 + i // 2))
        if blur:
            c.put(c.ring(cx, cy, size + .5, 1.0) * .5, "M", thr=0.3, lo=3, hi=5, under=True)
        if kind in ("shuriken4", "shuriken6", "star"):
            k = {"shuriken4": 4, "shuriken6": 6, "star": 5}[kind]
            c.put(c.spiky(cx, cy, size * .35, size + 1, k, a / TAU * k * (1 if kind != "star" else 0), sharp=2.2), "M", thr=0.06, lo=1, hi=4)
            c.dot(cx, cy, "M", 5)
            c.dot(cx - 1, cy - 1, "M", 0)
        elif kind == "chakram":
            c.put(c.ring(cx, cy, size, 1.6), "M", thr=0.15, lo=1, hi=4)
            for i in range(6):
                b = a + TAU * i / 6
                c.line(cx + math.cos(b) * size, cy + math.sin(b) * size, cx + math.cos(b + .5) * (size + 3), cy + math.sin(b + .5) * (size + 3), "M", 1, 3)
        elif kind == "boomerang":
            pts = [(-size, -size * .2), (0, -size * .9), (size * .3, -size * .6), (-size * .3, 0), (size * .3, size * .6), (0, size * .9), (-size, size * .2)]
            shaded(c, poly(c, rot_pts(pts, cx, cy, a)), lo=1, hi=5)
        elif kind == "axe":
            ux, uy = math.cos(a), math.sin(a)
            c.line(cx - ux * size, cy - uy * size, cx + ux * size * .8, cy + uy * size * .8, "A", 1, 3)
            ex, ey = cx + ux * size * .55, cy + uy * size * .55
            px_, py_ = -uy, ux
            bx, by = ex + px_ * size * .45, ey + py_ * size * .45
            m = (np.hypot(c.X - bx, c.Y - by) < size * .62) & (((c.X - ex) * px_ + (c.Y - ey) * py_) > -0.5)
            shaded(c, m.astype(float), lo=0, hi=5)
        elif kind in ("kunai", "dagger"):
            ln = size * 1.6
            pts = [(-ln * .4, -1.2), (ln * .2, -1.6), (ln, 0), (ln * .2, 1.6), (-ln * .4, 1.2)]
            shaded(c, poly(c, rot_pts(pts, cx, cy, a)), lo=0, hi=5)
            hx, hy = cx - math.cos(a) * ln * .6, cy - math.sin(a) * ln * .6
            c.line(cx - math.cos(a) * ln * .4, cy - math.sin(a) * ln * .4, hx, hy, "A", 2, 3)
            if kind == "kunai":
                c.put(c.ring(hx - math.cos(a) * 1.5, hy - math.sin(a) * 1.5, 1.6, .8), "A", thr=0.2, lo=1, hi=3)
        elif kind == "sickle":
            c.put(c.ring(cx + math.cos(a) * 1.5, cy + math.sin(a) * 1.5, size, 1.5) * (np.cos(np.arctan2(c.Y - cy, c.X - cx) - a) > -.2), "M", thr=0.15, lo=0, hi=4)
            c.line(cx, cy, cx - math.cos(a) * size, cy - math.sin(a) * size, "A", 2, 3)
    return fr


def afterimages(c, pts, grp="M", i=3):
    for (x, y) in pts:
        c.dot(x, y, grp, i)


# ================================================================== elemental helpers
def dome_loop(W, H, n=8, cx=None, gy=None, r=None, kind="dot", hexes=True, seed=3, sy=0.92):
    """Barrier bubble over a character (loop): bright rim, faint hex pattern, drifting sparks, ground ring."""
    cx = W / 2 if cx is None else cx
    gy = H - 4 if gy is None else gy
    r = (min(W, H * 1.6) * .44) if r is None else r
    rr_ = rng(seed)
    pts = [(rr_.uniform(0, TAU), rr_.random()) for _ in range(6)]
    fr = frames_of(W, H, n)
    cy = gy
    for f, c in enumerate(fr):
        ph = f / n
        d = np.hypot(c.X - cx, (c.Y - cy) / sy)
        top = c.Y <= cy + 1
        rim = np.clip(1 - np.abs(d - r) / 1.6, 0, 1) * top
        c.put(rim, "M", thr=0.25, lo=1, hi=3)
        if hexes:
            X = c.X - cx; Y = c.Y - cy
            sp = 6.0
            pat = ((np.abs(np.sin(np.pi * Y / sp)) < .2) | (np.abs(np.sin(np.pi * (Y * .5 + X * .866) / sp)) < .2) |
                   (np.abs(np.sin(np.pi * (Y * .5 - X * .866) / sp)) < .2))
            c.put(np.where(pat & (d < r - 1.5) & top & (c.bayer > -.2), .5, 0), "M", thr=0.3, lo=4, hi=4, under=True)
        # moving highlight arc
        th = np.arctan2(c.Y - cy, c.X - cx)
        hl = np.clip(np.cos(th + math.pi / 2 + math.sin(ph * TAU) * .9) * 3 - 2.2, 0, 1) * np.clip(1 - np.abs(d - (r - 2)) / 1.2, 0, 1) * top
        c.put(hl, "M", thr=0.2, lo=0, hi=1)
        c.put(c.ring(cx, gy, r, 1.3, sy=.3), "M", thr=0.25, lo=2, hi=4)
        for (a, p0) in pts:
            p = (p0 + ph) % 1
            x = cx + math.cos(a) * r * .7 * (1 - p * .3)
            y = gy - p * r * .9
            shape(c, kind, x, y, p, "M", 1)
    return fr


def beam(W=128, H=24, n=10, y=None, x0=2, w=4.0, kind="plain", seed=7, end_burst=True):
    """Horizontal beam fired to the right from x0 (pivot side). Grows in 2 frames, holds, thins out."""
    y = H / 2 if y is None else y
    nz = Noise(seed, 64, 8)
    r = rng(seed)
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        ext = [0.45, 1, 1, 1, 1, 1, 1, 1, 1, 1][min(9, f)] * (W - x0 - 2)
        wk = w * [.6, 1.1, 1.2, 1, 1, .95, .8, .6, .4, .25][min(9, int(f * 10 / n))]
        dx = c.X - x0
        wob = np.sin(c.X * .45 - f * 2.2) * (0.6 if kind in ("wave", "water") else 0.25)
        if kind == "zap":
            wob = (nz(c.X / 3 + f * 5, 0) - .5) * 3
        body = np.where((dx >= 0) & (dx <= ext), np.clip(1 - np.abs(c.Y - y - wob) / max(.6, wk), 0, 1), 0)
        c.put(body, "M", thr=0.12, lo=0, hi=4, gamma=.75)
        c.put(np.where((dx >= 0) & (dx <= ext), np.clip(1 - np.abs(c.Y - y - wob) / max(.4, wk * .35), 0, 1), 0), "M", thr=0.3, lo=0, hi=0)
        # muzzle flare
        if f < n - 2:
            c.put(c.disc(x0 + 1, y, wk * 1.5 + 1), "M", thr=0.1, lo=0, hi=2)
        # streams
        if kind in ("plain", "holy", "arcane"):
            for i in range(4):
                xx = x0 + ((i * 29 + f * 13) % max(1, int(ext)))
                c.line(xx, y - wk - 2, xx + 7, y - wk - 2, "M", 2, 4)
                c.line(xx + 12, y + wk + 2, xx + 18, y + wk + 2, "M", 2, 4)
        if kind in ("fire", "dark", "poison") and f < n - 1:
            for i in range(6):
                xx = x0 + 6 + ((i * 21 + f * 9) % max(1, int(ext - 6)))
                c.put(c.disc(xx, y + math.sin(i * 2 + f) * wk, wk * .8), "M", thr=0.25, lo=2, hi=5, under=True)
        if end_burst and 1 <= f < n - 2:
            ex = x0 + ext
            c.put(c.spiky(ex, y, wk, wk * 2.6 + 3, 7, f * .3), "M", thr=0.08, lo=0, hi=3)
            for _ in range(2):
                a = r.uniform(math.pi * .5, math.pi * 1.5)
                c.dot(ex + math.cos(a) * r.uniform(4, 9), y + math.sin(a) * r.uniform(2, 7), "M", 1)
    return fr


def cone(W=96, H=48, n=12, x0=4, y=None, length=None, spread=0.42, kind="dot", count=34, seed=9, field=None, grp="M"):
    """Breath / spray: particles stream out in a cone to the right (pivot = mouth)."""
    y = H / 2 if y is None else y
    length = (W - x0 - 4) if length is None else length
    r = rng(seed)
    nz = Noise(seed, 32, 16)
    items = [(r.uniform(-spread, spread), r.uniform(0, n * .6), r.uniform(.8, 1.2)) for _ in range(count)]
    fr = frames_of(W, H, n)
    life = n * .5
    for f, c in enumerate(fr):
        if field is not None and f < n - 2:
            on = min(1, (f + 1) / 3) * (1 if f < n - 4 else (n - 2 - f) / 2)
            dx = (c.X - x0) / length
            th = np.arctan2(c.Y - y, c.X - x0)
            heat = np.clip(1 - np.abs(th) / spread, 0, 1) * np.clip(1 - dx, 0, 1) * (dx > 0) * on
            heat *= (0.6 + .6 * nz(c.X / 4 - f * 2, c.Y / 4))
            c.put(heat, field, thr=0.22, lo=1 if field == "M" else 0, hi=5 if field == "M" else 3, dither=.1)
        for (a, t0, sp) in items:
            t = f - t0
            if 0 <= t < life:
                k = t / life
                d = length * k * sp
                x = x0 + math.cos(a) * d
                yy = y + math.sin(a) * d
                shape(c, kind, x, yy, k, grp, 0, math.cos(a) * 3, math.sin(a) * 3, size=1 if k > .5 else 2)
        if f < 3:
            c.put(c.disc(x0 + 2, y, 4 - f), "M", thr=0.05, lo=0, hi=2)
    return fr


def cage(W=48, H=48, n=12, cx=None, gy=None, bars=7, rx=13, height=30, kind="rock", seed=3, lock=False):
    """Bars / pillars shoot up around the target and close in; holds; then breaks."""
    cx = W / 2 if cx is None else cx
    gy = H - 6 if gy is None else gy
    r = rng(seed)
    fr = frames_of(W, H, n)
    deb = []
    for f, c in enumerate(fr):
        grow = ease_out(min(1, (f + 1) / 3))
        breaking = f >= n - 3
        items = []
        for i in range(bars):
            a = TAU * i / bars + .2
            x = cx + math.cos(a) * rx
            depth = math.sin(a)
            items.append((depth, x, gy + depth * 3))
        for depth, x, by in sorted(items):
            hgt = height * grow * (1 - (f - (n - 3)) * .35 if breaking else 1)
            if hgt < 1:
                continue
            dimk = 0 if depth > 0 else 1
            for yy in range(int(by - hgt), int(by)):
                s = (by - yy) / max(1, hgt)
                c.dot(x - 1, yy, "M", 2 + dimk)
                c.dot(x, yy, "M", 1 + dimk if kind != "dark" else 3)
                c.dot(x + 1, yy, "M", 4 + dimk if s > .1 else 5)
            c.dot(x, by - hgt, "M", 0)
        if f in (2, 3):
            c.put(c.ring(cx, gy, rx + 2, 1.4, sy=.32), "M", thr=0.25, lo=1, hi=4)
        if lock and 3 <= f < n - 3:
            c.icon("lock", cx, gy - height * .55)
        if f == n - 3:
            for _ in range(10):
                a = r.uniform(-math.pi, 0)
                deb.append(Particle(cx + r.uniform(-rx, rx), gy - r.uniform(4, height), math.cos(a) * 1.5, math.sin(a) * 1.8, 5, g=.3))
        for p in deb:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3))
                p.step()
    return fr


def trap(W=32, H=32, n=14, cx=None, gy=None, kind="star", glyph=True, seed=11, explode="burst"):
    """Ground trap: glyph blinks twice, then triggers (burst / spikes)."""
    cx = W / 2 if cx is None else cx
    gy = H - 8 if gy is None else gy
    fr = frames_of(W, H, n)
    bf = burst(W, H, n - 6, cx=cx, cy=gy - 4, flash=4, star=10, ring=(4, 12), sparks=8, spark_kind=kind if kind in ("star", "plus", "dot") else "streak", seed=seed)
    for f, c in enumerate(fr):
        if f < 6:
            on = f in (0, 1, 3, 4)
            c.put(c.ring(cx, gy, 8, 1.2, sy=.4), "M", thr=0.25, lo=1 if on else 3, hi=4)
            if glyph:
                c.put(c.star(cx, gy, 6, 2.6, .9, 0), "M", thr=0.2, lo=1 if on else 3, hi=4)
            if f == 4:
                c.sparkle(cx, gy - 3, 2, "M", 0)
        else:
            paste(c, bf[f - 6], 0, 0)
    return fr


def wall(W=96, H=48, n=14, gy=None, segs=8, x0=8, x1=None, height=32, kind="rock", seed=5, sway=0.0, wave=True):
    """A wall rises along the ground left->right (pillars of rock / ice / fire / light...)."""
    gy = H - 6 if gy is None else gy
    x1 = (W - 8) if x1 is None else x1
    r = rng(seed)
    nz = Noise(seed)
    cols = [(x0 + (x1 - x0) * i / (segs - 1), r.uniform(.75, 1.0), r.uniform(3.6, 4.8)) for i in range(segs)]
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        for i, (x, hk, wd) in enumerate(cols):
            t = f - (i * .5 if wave else 0)
            if t < 0:
                continue
            k = ease_out(min(1, (t + 1) / 3))
            if f >= n - 3:
                k *= 1 - (f - (n - 4)) * .3
            hgt = height * hk * k
            if hgt < 1:
                continue
            xx = x + math.sin(f * .9 + i) * sway
            if kind == "flame":
                heat = np.clip(1 - np.abs(c.X - xx) / (wd * 1.9 * (0.35 + .65 * np.clip((c.Y - (gy - hgt)) / max(1, hgt), 0, 1))), 0, 1)
                heat *= (c.Y <= gy) & (c.Y >= gy - hgt)
                heat *= 0.7 + .5 * nz(c.X / 3, c.Y / 3 + f)
                c.put(heat, "M", thr=0.25, lo=0, hi=5)
            else:
                pts = [(xx - wd, gy), (xx - wd * .8, gy - hgt * .8), (xx, gy - hgt), (xx + wd * .8, gy - hgt * .85), (xx + wd, gy)]
                shaded(c, poly(c, pts), lo=0 if kind in ("ice", "light") else 1, hi=5)
            if t < 2:
                c.put(c.disc(xx, gy, wd + 3, .4), "S", thr=0.3, lo=1, hi=3, under=True)
    return fr


def enchant_loop(W=32, H=32, n=8, kind="dot", seed=2, fire=False):
    """Weapon enchant (loop): a diagonal blade-shaped glow with a light sweep and particles peeling off."""
    r = rng(seed)
    pts = [(r.random(), r.uniform(-1, 1)) for _ in range(7)]
    nz = Noise(seed, 16, 16)
    fr = frames_of(W, H, n)
    x0, y0, x1, y1 = 6, 26, 26, 6
    for f, c in enumerate(fr):
        h, s = c.seg(x0, y0, x1, y1, 2.6, 1.0)
        glow = h * (0.65 + .35 * np.sin(np.clip(s, 0, 1) * 9 - f * TAU / n))
        if fire:
            glow *= 0.7 + .6 * nz(c.X / 2, c.Y / 2 + f * 2)
        c.put(glow, "M", thr=0.2, lo=1, hi=4)
        sw = (f / n) * 1.4 - .2
        c.put(np.where((np.abs(np.clip(s, 0, 1) - sw) < .08), h, 0), "M", thr=0.2, lo=0, hi=0)
        for (p0, side) in pts:
            p = (p0 + f / n) % 1
            bx = x0 + (x1 - x0) * p0; by = y0 + (y1 - y0) * p0
            shape(c, kind, bx + side * 3 + p * 3, by - p * 7, p, "M", 1)
        if f in (2, 6):
            c.sparkle(x1 - 2, y1 + 2, 2 if f == 2 else 1, "M", 0)
    return fr


def orb_loop(W=32, H=32, n=8, cx=None, cy=None, r=7, kind="dot", inward=True, seed=4, rings=True):
    """Charged sphere (loop) with particles being sucked in (or spat out)."""
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    rr = rng(seed)
    pts = [(rr.uniform(0, TAU), rr.random()) for _ in range(8)]
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        pul = .6 * math.sin(TAU * f / n)
        c.put(c.disc(cx, cy, r + pul), "M", thr=0.05, lo=0, hi=4, gamma=.8)
        c.put(c.disc(cx - 1.5, cy - 1.5, r * .35), "M", thr=0.05, lo=0, hi=0)
        if rings:
            a = TAU * f / n
            c.put(c.ring(cx, cy, r + 3, 1.0, sy=.35 + .25 * math.sin(a)), "M", thr=0.3, lo=2, hi=4)
        for (a, p0) in pts:
            p = (p0 + f / n) % 1
            d = (r + 10) * (1 - p) + r if inward else r + p * 10
            shape(c, kind, cx + math.cos(a) * d, cy + math.sin(a) * d, p if not inward else 1 - p, "M", 1)
    return fr


# ================================================================== pixel font + text pops
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "11110", "10001", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "11110", "10000", "10000", "10000", "11111"],
    "F": ["11111", "10000", "11110", "10000", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "11111", "10001", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "11100", "10010", "10001", "10001", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10010", "10001", "10001"],
    "S": ["01111", "10000", "01110", "00001", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "01010", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "01010", "00100", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "!": ["1", "1", "1", "1", "1", "0", "1"],
    ".": ["0", "0", "0", "0", "0", "0", "1"],
    " ": ["00", "00", "00", "00", "00", "00", "00"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "+": ["000", "010", "111", "010", "000", "000", "000"],
    "x": ["000", "000", "101", "010", "101", "000", "000"],
}


def text_mask(word, s=1, bold=True):
    gap = 2 if bold else 1
    glyphs = [FONT[ch] for ch in word]
    total = sum(len(g[0]) + gap for g in glyphs) - gap + (1 if bold else 0)
    m = np.zeros((7, max(1, total)), bool)
    x = 0
    for g in glyphs:
        for r_, line in enumerate(g):
            for cx_, ch in enumerate(line):
                if ch == "1":
                    m[r_, x + cx_] = True
                    if bold:
                        m[r_, x + cx_ + 1] = True
        x += len(g[0]) + gap
    row = np.repeat(np.arange(7, dtype=np.int8)[:, None], m.shape[1], 1)
    if s > 1:
        m = np.kron(m, np.ones((s, s), bool))
        row = np.kron(row, np.ones((s, s), np.int8))
    return m, row


def draw_text(c, word, cx, cy, s=1, d=0, shine=None, ramp=(1, 2, 3), outline=5, shadow=True, grp="M", squash=0):
    """Chunky outlined pixel text centred at (cx, cy). shine = x position of a diagonal highlight band."""
    m, row = text_mask(word, s)
    if squash:
        keep = [i for i in range(m.shape[0]) if i % (squash + 1) != 0] or [0]
        m = m[keep]; row = row[keep]
    h, w = m.shape
    ox, oy = int(round(cx - w / 2)), int(round(cy - h / 2))
    base, n = GROUPS[grp]
    pad = np.pad(m, 2)
    out = np.zeros_like(pad)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            out |= np.roll(np.roll(pad, dy, 0), dx, 1)
    if shadow:
        out |= np.roll(np.roll(out, 1, 0), 0, 1)
    ring = out & ~pad
    rowp = np.pad(row, 2, mode="edge")
    r0, r1, r2 = ramp
    fill = np.where(rowp <= 1, r0, np.where(rowp <= 4, r1, r2))
    fill = np.where((rowp == 0) & pad, max(0, r0 - 1), fill)
    yy, xx = np.mgrid[0:pad.shape[0], 0:pad.shape[1]]
    if shine is not None:
        band = ((xx + yy * .7) - shine)
        fill = np.where(pad & (band >= 0) & (band < 2.5 * s), 0, fill)
    for (mask, idxarr) in ((ring, np.full(pad.shape, outline)), (pad, fill)):
        Y = yy + oy - 2; X = xx + ox - 2
        ok = mask & (X >= 0) & (X < c.w) & (Y >= 0) & (Y < c.h)
        vals = np.minimum(idxarr + d, n - 1) + base
        c.code[Y[ok], X[ok]] = vals[ok]
    return w, h


def text_pop(W, H, n, word, mode="pop", s=2, ramp=(1, 2, 3), burst_lines=True, sparkles=True, hold_shine=True, seed=1,
             fade=3, banner=False, grp_lines="A"):
    """Animated word. modes: pop (big->settle), drop (falls & bounces), type (letters one by one),
    shake (jitter then sinks), slide (from left, overshoot), zoom (tiny -> big)."""
    r = rng(seed)
    fr = frames_of(W, H, n)
    cx, cy = W / 2, H / 2
    pops = [(r.uniform(6, W - 6), r.uniform(4, H - 4), int(r.integers(2, max(3, n - 3)))) for _ in range(6)]
    for f, c in enumerate(fr):
        d = max(0, f - (n - fade)) if fade else 0
        if banner:
            c.put(rrect_fill(c, cx, cy + 1, W - 6, s * 7 + 8, 3), "M", thr=0.02, lo=4, hi=5)
            c.put(rrect_ring(c, cx, cy + 1, W - 6, s * 7 + 8, 3, 1.0), "M", thr=0.3, lo=2, hi=3)
            dim_band = d
        if burst_lines and 0 < f < 6:
            radial_lines(c, cx, cy, 8 + f * 3, 14 + f * 5, 12, rot=.13, grp=grp_lines, i0=min(3, f // 2), i1=3, sy=.55)
        x, y, ss, word_now, sq = cx, cy, s, word, 0
        rp = ramp
        if mode == "pop":
            rp = (0, 0, 1) if f == 0 else ramp
            y = cy + [0, -2, 1, 0][min(3, f)]
        elif mode == "drop":
            ys = [-H, -H * .5, 0, 3, -2, 0]
            y = cy + (ys[f] if f < len(ys) else 0)
            sq = 1 if f == 3 else 0
        elif mode == "type":
            k = min(len(word), f // 1 + 1)
            word_now = word[:k] + " " * 0
            x = cx - (len(word) - k) * 3 * s
        elif mode == "shake":
            x = cx + ([-3, 3, -2, 2, -1, 1] + [0] * n)[f]
            y = cy + max(0, f - 6) * 1.5
        elif mode == "slide":
            xs = [-W, -W * .4, 6, -3, 1, 0]
            x = cx + (xs[f] if f < len(xs) else 0)
        elif mode == "zoom":
            ss = max(1, min(s, f + 1)) if f < s else s
        shine = None
        if hold_shine and f >= 4:
            shine = (f - 4) * 9 - 10
        try:
            draw_text(c, word_now, x, y, s=ss, d=d, shine=shine, ramp=rp if mode == "pop" else ramp, squash=sq)
        except Exception:
            draw_text(c, word_now, x, y, s=s, d=d, shine=shine, ramp=ramp)
        if sparkles:
            for (sx, sy_, t0) in pops:
                a = f - t0
                if 0 <= a < 3:
                    c.sparkle(sx, sy_, [2, 1, 0][a], "A", a)
    return fr
