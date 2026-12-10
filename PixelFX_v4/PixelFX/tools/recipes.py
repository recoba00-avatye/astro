"""Reusable pixel-effect recipes. Each returns a list of Canvas frames.

All randomness is seeded, so builds are repeatable. Looping recipes use
phase-based particles (position = f(phase)) so frame n wraps to frame 0.
"""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak

TAU = math.tau


def rng(seed):
    return np.random.default_rng(seed)


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def frames_of(W, H, n):
    return [Canvas(W, H) for _ in range(n)]


# ------------------------------------------------------------ particle shapes
def shape(c, kind, x, y, k=0.0, grp="M", base=0, vx=0.0, vy=0.0, size=1):
    """Draw one particle. k = age 0..1 (darkens toward 1)."""
    n = 6 if grp == "M" else 4
    idx = min(n - 1, base + int(k * (n - 1 - base) + 0.0001))
    if kind == "dot":
        c.dot(x, y, grp, idx, size)
    elif kind == "dot2":
        c.dot(x, y, grp, idx, 2 if k < 0.6 else 1)
    elif kind == "plus":
        c.sparkle(x, y, 1 if k < 0.7 else 0, grp, idx)
    elif kind == "star":
        c.sparkle(x, y, 2 if k < 0.35 else (1 if k < 0.75 else 0), grp, idx)
    elif kind == "streak":
        c.line(x - vx * 1.2, y - vy * 1.2, x, y, grp, min(n - 1, idx + 2), idx)
    elif kind == "bubble":
        r = 1 if k < 0.5 else 2
        if r == 1:
            c.dot(x, y, grp, idx); c.dot(x + 1, y, grp, idx); c.dot(x, y + 1, grp, idx); c.dot(x + 1, y + 1, grp, min(n - 1, idx + 1))
        else:
            for dx, dy in ((0, -1), (1, -1), (-1, 0), (2, 0), (-1, 1), (2, 1), (0, 2), (1, 2)):
                c.dot(x + dx, y + dy, grp, min(n - 1, idx + 1))
            c.dot(x, y, grp, 0)
    elif kind in ("flame", "drop", "snow", "leaf", "plus_s", "flower", "heart", "z", "star5", "note", "skull", "bolt", "gem", "arrow_up", "shield", "swirl"):
        name = {"star5": "star"}.get(kind, kind)
        c.icon(name, x, y, dim=min(3, int(k * 3)))
    elif kind == "ember":
        c.dot(x, y, grp, idx)
        if k < 0.5:
            c.dot(x, y + 1, grp, min(n - 1, idx + 2))
    else:
        c.dot(x, y, grp, idx)


# ------------------------------------------------------------ burst / impact
def burst(W, H, n=8, cx=None, cy=None, flash=5.0, star=12.0, star_w=2.2, star_rot=0.0, diag=True,
          ring=(6, 16), ring_th=2.0, ring_grp="M", sparks=8, spark_sp=(2.6, 3.8), spark_kind="streak",
          spark_grp="M", spark_g=0.0, spark_life=(3, 6), debris=0, debris_g=0.3, shape_kind="star",
          spiky_n=10, sparkles=0, smoke=0, seed=1, power=1.0):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    r = rng(seed)
    fr = frames_of(W, H, n)
    parts = []
    deb = []
    pops = [(cx + r.uniform(-W * .38, W * .38), cy + r.uniform(-H * .38, H * .38), int(r.integers(2, max(3, n - 2)))) for _ in range(sparkles)]
    puffs = [(r.uniform(0, TAU), r.uniform(.4, 1.0)) for _ in range(smoke)]
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(cx, cy, flash), "M", thr=0.04, lo=0, hi=1)
            if star:
                c.put(c.star(cx, cy, star * .6, star * .6, star_w * .7, star_rot), "M", thr=0.15, lo=0, hi=2)
        elif f == 1:
            if shape_kind == "spiky":
                c.put(c.spiky(cx, cy, flash * 1.4, star, spiky_n, .1), "M", thr=0.06, gamma=0.75)
            elif shape_kind == "circle":
                c.put(c.disc(cx, cy, star * .7), "M", thr=0.05, gamma=0.8)
            else:
                c.put(c.star(cx, cy, star, star, star_w, star_rot), "M", thr=0.08)
                if diag:
                    c.put(c.star(cx, cy, star * .55, star * .55, star_w * .7, star_rot + math.pi / 4), "M", thr=0.15, lo=1)
            c.put(c.disc(cx, cy, flash * 1.05), "M", thr=0.05, lo=0, hi=2)
        elif f == 2:
            if ring:
                c.put(c.ring(cx, cy, ring[0] + (ring[1] - ring[0]) * .45, ring_th), ring_grp, thr=0.15, lo=1 if ring_grp == "M" else 0)
            c.put(c.star(cx, cy, star * .7, star * .7, star_w * .7, star_rot), "M", thr=0.15, lo=0, hi=3)
            c.put(c.disc(cx, cy, flash * .55), "M", thr=0.05, lo=0, hi=1)
        elif f == 3 and ring:
            c.put(c.ring(cx, cy, ring[0] + (ring[1] - ring[0]) * .8, ring_th * .75), ring_grp, thr=0.25, lo=2 if ring_grp == "M" else 1)
            c.put(c.star(cx, cy, star * .35, star * .35, star_w * .5, star_rot), "M", thr=0.2, lo=1, hi=3)
        elif f == 4 and ring:
            c.put(c.ring(cx, cy, ring[1], ring_th * .55), ring_grp, thr=0.4, dither=0.4, lo=3 if ring_grp == "M" else 2)
        # smoke puffs
        if smoke and f >= 2:
            k = (f - 2) / max(1, n - 3)
            blobs = [(cx + math.cos(a) * (flash + k * star * .9 * d), cy + math.sin(a) * (flash + k * star * .9 * d) - k * 4, 2.5 + 3 * k) for a, d in puffs]
            puff_layer(c, blobs, dissolve=max(0, k - .45) * 1.6, seed=seed + f)
        if f == 1:
            for i in range(sparks):
                a = TAU * i / max(1, sparks) + r.uniform(-.3, .3)
                sp = r.uniform(*spark_sp) * power
                parts.append(Particle(cx + math.cos(a) * flash, cy + math.sin(a) * flash, math.cos(a) * sp, math.sin(a) * sp,
                                      int(r.integers(*spark_life)), g=spark_g, drag=0.8 if spark_g == 0 else 0.92))
            for i in range(debris):
                a = r.uniform(0, TAU); sp = r.uniform(1.8, 3.2) * power
                deb.append(Particle(cx + math.cos(a) * flash, cy + math.sin(a) * flash, math.cos(a) * sp, math.sin(a) * sp - 1.4,
                                    int(r.integers(5, 9)), g=debris_g, drag=0.94, size=int(r.integers(1, 3))))
        for p in parts:
            if p.alive:
                shape(c, spark_kind, p.x, p.y, p.k, spark_grp, 0, p.vx, p.vy)
                p.step()
        for p in deb:
            if p.alive:
                c.dot(p.x, p.y, "M", 3 + int(p.k * 2.9), p.size)
                p.step()
        for (sx, sy, t0) in pops:
            a = f - t0
            if 0 <= a < 3:
                c.sparkle(sx, sy, [2, 1, 0][a], "A", a)
    return fr


# ------------------------------------------------------------ smoke / puffs
def puff_layer(c, blobs, grp="S", dissolve=0.0, seed=0, lo=0):
    """Lit cloud from (x, y, r) blobs. Light from top-left."""
    if not blobs:
        return
    D = c.zeros()
    for (x, y, rr) in blobs:
        if rr > 0.3:
            D = np.maximum(D, np.clip(1 - np.hypot(c.X - x, c.Y - y) / rr, 0, 1))
    if dissolve > 0:
        nz = Noise(seed + 900)(c.X / 2.5, c.Y / 2.5)
        D = np.where(nz < dissolve, 0, D)
    k = 2
    Ds = np.roll(np.roll(D, -k, 0), -k, 1)
    lit = np.clip((Ds - D) * 3.0 + 0.55, 0, 1)
    c.put(np.where(D > 0.04, 0.05 + lit * 0.95, 0), grp, thr=0.02, lo=lo)


def puffs(W, H, n=8, cx=None, cy=None, count=6, spread=10, rise=0.6, r0=2.0, r1=6.0, dirs=None, seed=3, grp="S", flash=False, ring=False):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    r = rng(seed)
    blobs = []
    for i in range(count):
        a = dirs[i % len(dirs)] if dirs else TAU * i / count + r.uniform(-.4, .4)
        d = r.uniform(.6, 1.0) * spread
        blobs.append((a, d, r.uniform(.7, 1.2)))
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        k = f / max(1, n - 1)
        e = ease_out(k * 1.3)
        bl = [(cx + math.cos(a) * d * e, cy + math.sin(a) * d * e * .6 - rise * f, (r0 + (r1 - r0) * e) * s * (1 - max(0, k - .7) * 1.5)) for a, d, s in blobs]
        puff_layer(c, bl, grp, dissolve=max(0, k - .4) * 1.4, seed=seed + f)
        if flash and f == 0:
            c.put(c.disc(cx, cy, r1 * .8), "M", thr=0.05, lo=0, hi=2)
        if ring and 0 < f < 4:
            c.put(c.ring(cx, cy, spread * (.4 + f * .3), 1.4, sy=.5), "M", thr=0.3, lo=1 + f, hi=5)
    return fr


# ------------------------------------------------------------ vertical pillar / beam
def pillar(W, H, n=12, x=None, ground=None, width=7.0, height=None, rise=3, hold=5, wobble=0.0, taper=0.15,
           particles=10, p_kind="dot", p_dir=-1, p_grp="M", base_ring=True, rings=0, top="round", seed=5, flicker=True,
           core=0.45):
    x = W / 2 if x is None else x
    ground = H - 6 if ground is None else ground
    height = (ground - 4) if height is None else height
    r = rng(seed)
    nz = Noise(seed)
    fr = frames_of(W, H, n)
    parts = [(r.uniform(-1, 1), r.random(), r.uniform(.6, 1.2)) for _ in range(particles)]
    for f, c in enumerate(fr):
        if f < rise:
            top_y = ground - height * ease_out((f + 1) / rise)
            wk = 0.55 + 0.45 * (f + 1) / rise
        elif f < rise + hold:
            top_y = ground - height
            wk = 1.0 + (0.08 * math.sin(f * 2.1) if flicker else 0)
        else:
            k = (f - rise - hold + 1) / max(1, n - rise - hold)
            top_y = ground - height * (1 - 0.2 * k)
            wk = max(0.0, 1 - k)
        w = width * wk
        if w > 0.3:
            dy = np.clip((ground - c.Y) / max(1, height), 0, 1)
            wloc = w * (1 - taper * dy)
            wob = wobble * (nz(c.Y / 4.0 + f * 1.3, 0.5) - .5) * 2
            prof = 1 - np.abs(c.X - x - wob) / np.maximum(wloc, .4)
            inside = (c.Y >= top_y) & (c.Y <= ground + 1)
            if top == "round":
                inside &= (c.Y > top_y + w) | (np.hypot((c.X - x) / max(w, .5), (c.Y - top_y - w) / max(w, .5)) <= 1.0)
            fade_top = np.clip((c.Y - top_y) / 6.0, 0.25, 1)
            heat = np.where(inside, np.clip(prof, 0, 1) * fade_top, 0)
            if flicker:
                heat = heat * (0.8 + 0.3 * nz(c.X / 3.0, c.Y / 3.0 + f * 1.7))
            c.put(heat, "M", thr=0.08, gamma=0.7 if core > 0.3 else 1.0)
        if base_ring and f < n - 1:
            br = width * (1.4 + 0.25 * min(f, rise + hold)) * (1 if f < rise + hold else max(.2, wk))
            c.put(c.ring(x, ground, br, 1.6, sy=.35), "M", thr=0.25, lo=1, hi=4, under=True)
            c.put(c.disc(x, ground, br * .8, sy=.35) * .7, "M", thr=0.3, lo=2, hi=4, under=True)
        for i in range(rings):
            ph = ((f / n) * 1.5 + i / max(1, rings)) % 1
            if f < rise + hold + 1:
                ry = ground - height * ph
                rr = width * (1.8 - ph * .8)
                c.put(c.ring(x, ry, rr, 1.0, sy=.32), "M", thr=0.3, lo=1, hi=3, under=False)
        for (px, ph0, sp) in parts:
            ph = (ph0 + f / n * sp) % 1
            if f >= rise + hold + 2:
                continue
            py = ground - ph * height if p_dir < 0 else (ground - height) + ph * height
            shape(c, p_kind, x + px * width * 1.9, py, ph if p_dir < 0 else 1 - ph, p_grp, 0)
    return fr


# ------------------------------------------------------------ ground spikes
def spikes(W, H, n=11, ground=None, items=None, style="ice", seed=7, grow=2, hold=4, shards=True, dust=True):
    """items = [(x, height, half_width, delay, lean)]"""
    ground = H - 4 if ground is None else ground
    r = rng(seed)
    if items is None:
        items = [(W / 2, H * .7, 5, 0, 0)]
    fr = frames_of(W, H, n)
    bits = []
    for f, c in enumerate(fr):
        for (sx, sh, sw, dl, lean) in items:
            t = f - dl
            if t < 0:
                continue
            if t < grow:
                hk = ease_out((t + 1) / grow)
            elif t < grow + hold:
                hk = 1.0
            else:
                hk = None
            if hk is not None:
                tipx = sx + lean * sh * hk
                tipy = ground - sh * hk
                _tri(c, sx - sw, ground, sx + sw, ground, tipx, tipy, style)
                if t == 0:
                    c.dot(tipx, tipy, "M", 0)
            elif t == grow + hold and shards:
                for _ in range(5):
                    yy = ground - r.uniform(.1, .9) * sh
                    bits.append(Particle(sx + r.uniform(-sw, sw) * .6, yy, r.uniform(-1.6, 1.6), r.uniform(-2.2, -.4), int(r.integers(4, 7)), g=0.35, drag=0.95, size=int(r.integers(1, 3))))
            if dust and t in (0, 1, 2):
                for side in (-1, 1):
                    c.put(c.disc(sx + side * (sw + 1 + t * 2), ground - 1 - t * .5, 2.0 + t * .7), "S", thr=0.25, lo=t, under=True)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 4), p.size)
                p.step()
    return fr


def _tri(c, x0, y0, x1, y1, x2, y2, style):
    """Shaded spike triangle (base x0..x1 on y0, tip x2,y2)."""
    X, Y = c.X, c.Y

    def edge(ax, ay, bx, by):
        return (bx - ax) * (Y - ay) - (by - ay) * (X - ax)
    e0 = edge(x0, y0, x1, y1); e1 = edge(x1, y1, x2, y2); e2 = edge(x2, y2, x0, y0)
    inside = ((e0 <= 0) & (e1 <= 0) & (e2 <= 0)) | ((e0 >= 0) & (e1 >= 0) & (e2 >= 0))
    if not inside.any():
        return
    mid = (x0 + x1) / 2
    # centre line from base mid to tip
    t = np.clip((y0 - Y) / max(1e-3, y0 - y2), 0, 1)
    cxl = mid + (x2 - mid) * t
    left = X < cxl
    code = c.code
    base_m = 1  # GROUPS M base
    if style == "ice":
        light, dark = 1, 3
    elif style == "rock":
        light, dark = 2, 4
    elif style == "thorn":
        light, dark = 2, 4
    else:
        light, dark = 1, 3
    vals = np.where(left, light, dark)
    # outline: pixels inside whose 4-neighbour is outside
    pad = np.pad(inside, 1)
    border = inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    vals = np.where(border, 5, vals)
    # highlight stripe left of centre line
    hl = inside & ~border & (np.abs(X - (cxl - 1.2)) < 0.6)
    vals = np.where(hl, 0 if style == "ice" else 1, vals)
    code[inside] = (base_m + vals)[inside]


# ------------------------------------------------------------ ground nova / ring wave
def nova(W, H, n=9, cx=None, cy=None, r_max=None, sy=0.4, th=3.0, style="ring", fill=True, seed=9,
         p_kind="dot", particles=10, p_grp="M", spikes_n=0, flash=True):
    cx = W / 2 if cx is None else cx
    cy = H * .6 if cy is None else cy
    r_max = W * .46 if r_max is None else r_max
    r = rng(seed)
    nz = Noise(seed)
    fr = frames_of(W, H, n)
    parts = []
    for f, c in enumerate(fr):
        k = ease_out((f + 1) / (n * .75))
        rad = r_max * k
        t = max(0.8, th * (1 - f / n * .7))
        if fill and f < n * .6:
            c.put(c.disc(cx, cy, rad, sy) * (0.55 - f / n * .5), "M", thr=0.1, lo=2, hi=5, dither=0.1)
        if f < n - 1:
            heat = c.ring(cx, cy, rad, t, sy)
            if style == "jagged":
                heat = heat * (0.6 + 0.6 * nz(np.arctan2(c.Y - cy, (c.X - cx) * sy) * 3 + 10, f * .5))
            c.put(heat, "M", thr=0.2 + f * .03, lo=0 if f < 2 else min(3, f // 2), hi=5)
        if flash and f == 0:
            c.put(c.disc(cx, cy, r_max * .3, sy), "M", thr=0.05, lo=0, hi=1)
            c.put(c.star(cx, cy - 1, r_max * .4, r_max * .25, 1.3), "M", thr=0.2, lo=0, hi=1)
        if spikes_n and 1 <= f <= n - 3:
            for i in range(spikes_n):
                a = TAU * i / spikes_n + 0.3
                px = cx + math.cos(a) * rad; py = cy + math.sin(a) * rad * sy
                hgt = (6 - abs(f - 3) * 1.2) * (1 if (i + f) % 2 else .7)
                if hgt > 1:
                    c.line(px, py, px, py - hgt, "M", 4, 0)
                    c.dot(px, py - hgt, "M", 0)
        if f >= 1 and f < n - 2:
            for _ in range(max(1, particles // 4)):
                a = r.uniform(0, TAU)
                parts.append(Particle(cx + math.cos(a) * rad, cy + math.sin(a) * rad * sy, math.cos(a) * .4, -r.uniform(.5, 1.4), int(r.integers(3, 6)), drag=.92))
        for p in parts:
            if p.alive:
                shape(c, p_kind, p.x, p.y, p.k, p_grp, 0, p.vx, p.vy)
                p.step()
    return fr


# ------------------------------------------------------------ falling rain over an area
def rain(W, H, n=14, ground=None, count=10, kind="streak", angle=0.35, fall=26, fall_frames=3, impact="burst",
         seed=11, spread=None, loop=False, item_size=1.0, warn=False, impact_r=4.0):
    ground = H - 8 if ground is None else ground
    spread = W * .8 if spread is None else spread
    r = rng(seed)
    items = []
    for i in range(count):
        tx = W / 2 + r.uniform(-.5, .5) * spread
        ty = ground + r.uniform(-4, 3)
        t0 = (i / count) * (n - fall_frames - (0 if loop else 4)) + r.uniform(0, 1)
        items.append((tx, ty, t0))
    dx = math.sin(angle); dy = math.cos(angle)
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        if warn and f < n - 2:
            c.put(c.ring(W / 2, ground, spread * .55, 2.6, sy=.32), "M", thr=0.35, lo=3, hi=5)
        for (tx, ty, t0) in items:
            for rep in ((0, n) if loop else (0,)):
                tt = f - t0 + rep
                if 0 <= tt < fall_frames:
                    k = (tt + 1) / fall_frames
                    hx = tx - dx * fall * (1 - k); hy = ty - dy * fall * (1 - k)
                    _rain_item(c, kind, hx, hy, dx, dy, item_size)
                elif fall_frames <= tt < fall_frames + 4:
                    a = int(tt - fall_frames)
                    _impact(c, impact, tx, ty, a, impact_r)
    return fr


def _rain_item(c, kind, hx, hy, dx, dy, s):
    if kind == "streak":
        c.line(hx - dx * 9 * s, hy - dy * 9 * s, hx, hy, "M", 4, 0)
        c.line(hx - dx * 9 * s + 1, hy - dy * 9 * s, hx + 1, hy, "M", 5, 2)
    elif kind == "arrow":
        c.line(hx - dx * 10 * s, hy - dy * 10 * s, hx, hy, "M", 3, 1)
        c.dot(hx, hy, "M", 0); c.dot(hx - dx * 10 * s - 1, hy - dy * 10 * s, "A", 1); c.dot(hx - dx * 10 * s + 1, hy - dy * 10 * s, "A", 1)
    elif kind == "drop":
        c.line(hx - dx * 5, hy - dy * 5, hx, hy, "M", 3, 1)
    elif kind == "icicle":
        for i in range(7):
            w = (7 - i) / 7 * 1.5 * s
            c.line(hx - dx * (i + 1) * 1.2 * s - w, hy - dy * (i + 1) * 1.2 * s, hx - dx * (i + 1) * 1.2 * s + w, hy - dy * (i + 1) * 1.2 * s, "M", 1 + i // 2, 2 + i // 2)
        c.dot(hx, hy, "M", 0)
    elif kind == "meteor":
        rad = 3.2 * s
        h = c.disc(hx, hy, rad)
        tail, _ = c.seg(hx, hy, hx - dx * 14 * s, hy - dy * 14 * s, rad * .95, .4)
        c.put(np.maximum(h, tail * .8), "M", thr=0.12, gamma=0.8)
        c.put(c.disc(hx + dx * .5, hy + dy * .5, rad * .55), "M", thr=0.05, lo=0, hi=1)
    elif kind == "bolt":
        y0 = max(0, hy - 90); x = hx
        pts = [(x, y0)]
        rr = np.random.default_rng(int(hx * 7 + hy))
        for i in range(1, 9):
            pts.append((hx + rr.uniform(-4, 4) * (1 - i / 9), y0 + (hy - y0) * i / 8))
        for a, b in zip(pts, pts[1:]):
            c.line(a[0], a[1], b[0], b[1], "M", 0, 1)
            c.line(a[0] + 1, a[1], b[0] + 1, b[1], "M", 3, 3)
    elif kind == "star":
        c.sparkle(hx, hy, 2, "A", 0)
        c.line(hx - dx * 8, hy - dy * 8, hx, hy, "A", 3, 1)
    elif kind == "flake":
        c.icon("snow", hx, hy)
    elif kind == "leaf":
        c.icon("leaf", hx, hy)


def _impact(c, kind, x, y, a, r=4.0):
    if kind == "burst":
        if a == 0:
            c.put(c.disc(x, y, r * .8, .6), "M", thr=0.05, lo=0, hi=2)
            c.put(c.star(x, y - 1, r * 1.6, r, 1.1), "M", thr=0.2, lo=0, hi=2)
        elif a == 1:
            c.put(c.ring(x, y, r * 1.1, 1.2, .45), "M", thr=0.3, lo=1, hi=4)
        elif a == 2:
            c.put(c.ring(x, y, r * 1.6, 1.0, .45), "M", thr=0.4, lo=3, hi=5, dither=.3)
    elif kind == "splash":
        if a < 3:
            for s in (-1, 1):
                c.line(x, y, x + s * (2 + a * 2), y - 3 + a, "M", 1 + a, 2 + a)
            c.put(c.ring(x, y, 2 + a * 1.5, 1.0, .4), "M", thr=0.3, lo=1 + a, hi=5)
    elif kind == "boom":
        if a == 0:
            c.put(c.disc(x, y - 2, r * 1.3), "M", thr=0.04, lo=0, hi=2)
        elif a < 4:
            blobs = [(x + dx * a * 1.4, y - 2 - a * 1.2 + dy, r * (1.0 - a * .15)) for dx, dy in ((-1, 0), (1, 0), (0, -1.5))]
            puff_layer(c, blobs, "S", dissolve=a * .15, seed=int(x))
            c.put(c.disc(x, y - 2, r * (1 - a * .3)), "M", thr=0.2, lo=1 + a, hi=5)
    elif kind == "shatter":
        for i in range(5):
            ang = -math.pi / 2 + (i - 2) * .6
            c.dot(x + math.cos(ang) * (2 + a * 2), y + math.sin(ang) * (2 + a * 2) + a * a * .5, "M", 1 + a)
    elif kind == "dust":
        if a < 4:
            puff_layer(c, [(x - 2 - a, y - 1 - a * .5, 2 + a * .6), (x + 2 + a, y - 1 - a * .5, 2 + a * .6)], "S", dissolve=a * .2, seed=int(x + y))


# ------------------------------------------------------------ looping aura on a body
def aura_loop(W, H, n=8, cx=None, ground=None, body_w=10, height=26, kind="dot", count=12, grp="M",
              base=True, base_pulse=True, sides=False, seed=13, speed=1.0, rise=True, sway=1.0, glow=0.0):
    cx = W / 2 if cx is None else cx
    ground = H - 5 if ground is None else ground
    r = rng(seed)
    parts = [(r.uniform(-1, 1), r.random(), r.uniform(.7, 1.3), r.random()) for _ in range(count)]
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        ph0 = f / n
        if glow > 0:
            g = c.disc(cx, ground - height * .45, body_w * 1.3, sy=1.6) * glow * (0.85 + .15 * math.sin(ph0 * TAU))
            c.put(g, "M", thr=0.12, lo=3, hi=5)
        if base:
            pr = body_w * (1.15 + (0.12 * math.sin(ph0 * TAU) if base_pulse else 0))
            c.put(c.ring(cx, ground, pr, 1.4, sy=.35), "M", thr=0.25, lo=1, hi=4)
            c.put(c.disc(cx, ground, pr * .85, sy=.35) * .6, "M", thr=0.3, lo=3, hi=5, under=True)
        if sides:
            for s in (-1, 1):
                for yy in range(int(ground - height), int(ground)):
                    v = math.sin((yy / 5.0) + ph0 * TAU * 2 * s)
                    if v > 0.55:
                        c.dot(cx + s * (body_w + 0.5), yy, "M", 2 if v > .85 else 3)
        for (px, p0, sp, wob) in parts:
            ph = (p0 + ph0 * round(sp * speed)) % 1 if round(sp * speed) else (p0 + ph0) % 1
            x = cx + px * body_w + math.sin((ph + wob) * TAU) * sway
            y = ground - ph * height if rise else (ground - height) + ph * height
            k = ph if rise else 1 - ph
            shape(c, kind, x, y, k, grp, 0)
    return fr


# ------------------------------------------------------------ status icons over the head
def orbit_loop(W, H, n=8, cx=None, cy=None, rx=9, ry=3, count=3, icon="star", spin=1, bob=0.0, seed=0):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        items = []
        for i in range(count):
            a = TAU * (i / count + spin * f / n)
            x = cx + math.cos(a) * rx; y = cy + math.sin(a) * ry + bob * math.sin(TAU * f / n)
            items.append((math.sin(a), x, y))
        for depth, x, y in sorted(items):
            dim = 0 if depth > 0 else 1
            if icon in ("dot", "plus"):
                shape(c, icon, x, y, .2 if dim else 0)
            else:
                c.icon(icon, x, y, dim=dim)
    return fr


def bob_loop(W, H, n=8, cx=None, cy=None, icon="skull", amp=1.5, sparkle=True, flip_every=0):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        y = cy + round(amp * math.sin(TAU * f / n))
        c.icon(icon, cx, y)
        if sparkle and f in (1, 5):
            c.sparkle(cx + (6 if f == 1 else -6), y - 4, 1, "M", 0)
    return fr


def rise_icons_loop(W, H, n=12, cx=None, base_y=None, icon="z", count=3, dx=5, dy=-14):
    """Icons (zzz, notes) rising one after another, growing then fading."""
    cx = W / 2 if cx is None else cx
    base_y = H - 6 if base_y is None else base_y
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        for i in range(count):
            ph = (f / n + i / count) % 1
            x = cx + ph * dx + math.sin(ph * TAU) * 1.5
            y = base_y + ph * dy
            dim = 0 if ph < .5 else (1 if ph < .8 else 2)
            if ph < .25:
                c.dot(x, y, "M", 1); c.dot(x + 1, y, "M", 2)
            else:
                c.icon(icon, x, y, dim=dim)
    return fr


# ------------------------------------------------------------ small tick pop (DoT)
def tick_pop(W, H, n=7, cx=None, cy=None, kind="drop", count=6, sp=(1.6, 2.6), g=0.25, up=-1.2,
             ring=True, flash_r=4.0, seed=17, icon=None, grp="M"):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    r = rng(seed)
    parts = []
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(cx, cy, flash_r), "M", thr=0.05, lo=0, hi=2)
        elif f == 1:
            c.put(c.disc(cx, cy, flash_r * .7), "M", thr=0.05, lo=0, hi=3)
            if ring:
                c.put(c.ring(cx, cy, flash_r * 1.4, 1.3), "M", thr=0.25, lo=1, hi=4)
        elif f == 2 and ring:
            c.put(c.ring(cx, cy, flash_r * 2.0, 1.0), "M", thr=0.35, lo=3, hi=5, dither=.3)
        if icon and 1 <= f <= n - 2:
            c.icon(icon, cx, cy - 3 - f * 1.5, dim=max(0, f - 3))
        if f == 0:
            for i in range(count):
                a = -math.pi / 2 + (i - (count - 1) / 2) * (2.6 / max(1, count - 1)) + r.uniform(-.2, .2)
                s = r.uniform(*sp)
                parts.append(Particle(cx, cy, math.cos(a) * s, math.sin(a) * s + up * .3, int(r.integers(4, n)), g=g, drag=.93))
        for p in parts:
            if p.alive:
                shape(c, kind, p.x, p.y, p.k, grp, 0, p.vx, p.vy)
                p.step()
    return fr


# ------------------------------------------------------------ looping cloud / field
def cloud_loop(W, H, n=8, cx=None, cy=None, rx=None, ry=None, grp="S", fire=False, bubbles=6, b_kind="bubble",
               seed=19, dens=1.0, ground=False, lo=0):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    rx = W * .42 if rx is None else rx
    ry = H * .3 if ry is None else ry
    nz = Noise(seed, 32, 32)
    r = rng(seed)
    parts = [(r.uniform(-1, 1), r.random(), r.random()) for _ in range(bubbles)]
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        a = TAU * f / n
        ox, oy = math.cos(a) * 2.0, math.sin(a) * 2.0
        e = np.clip(1 - np.hypot((c.X - cx) / rx, (c.Y - cy) / ry), 0, 1)
        val = nz.fbm(c.X / 6 + ox, c.Y / 5 + oy, 2)
        D = np.clip(e * (0.5 + val) * 1.6 * dens - 0.25, 0, 1)
        k = 2
        Ds = np.roll(np.roll(D, -k, 0), -k, 1)
        lit = np.clip((Ds - D) * 3.0 + 0.55, 0, 1)
        if fire:
            c.put(np.where(D > 0.05, D * (0.6 + .6 * lit), 0), "M", thr=0.06, lo=1, hi=5)
        else:
            c.put(np.where(D > 0.05, 0.05 + lit * 0.95, 0), grp, thr=0.02, lo=lo)
        for (px, p0, wob) in parts:
            ph = (p0 + f / n) % 1
            x = cx + px * rx * .8 + math.sin((ph + wob) * TAU) * 1.2
            y = cy + ry * .4 - ph * ry * 1.6
            shape(c, b_kind, x, y, ph, "M", 1)
    return fr


# ------------------------------------------------------------ magic circle
def magic_circle(W, H, n=12, cx=None, cy=None, r=None, sy=0.42, mode="once", sides=6, runes=8, rot=0.6,
                 seed=23, inner=0.62, glow=True):
    """mode once = draw in, spin, fade. loop = just spin (seamless)."""
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    r = (min(W / 2, H / 2 / sy) - 3) if r is None else r
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        if mode == "loop":
            rev, fade, ang = 1.0, 0, rot * TAU * f / n / max(1, sides) * sides / sides
            ang = TAU / sides * f / n  # one symmetry step per loop -> seamless
        else:
            rev = min(1.0, (f + 1) / (n * .35))
            fade = max(0, f - int(n * .72))
            ang = rot * f / n
        lo = min(4, fade)
        if glow and rev >= 1:
            c.put(c.disc(cx, cy, r, sy) * .45, "M", thr=0.2, lo=4, hi=5)
        # rings revealed by angle
        dx = c.X - cx; dy = (c.Y - cy) / sy
        th = (np.arctan2(dy, dx) + math.pi / 2) % TAU
        mask = th <= rev * TAU
        rt = max(1.1, 0.95 / sy)
        c.put(c.ring(cx, cy, r, rt, sy), "M", thr=0.3, lo=1 + lo, hi=5, mask=mask)
        c.put(c.ring(cx, cy, r * inner, rt * .85, sy), "M", thr=0.35, lo=2 + lo // 2, hi=5, mask=mask)
        # polygon star
        if rev >= .6:
            # two overlapping plain polygons (no star symbols)
            for off, rk in ((0.0, inner), (math.pi / sides, inner * .78)):
                pts = [(cx + math.cos(ang + off + TAU * i / sides) * r * rk, cy + math.sin(ang + off + TAU * i / sides) * r * rk * sy) for i in range(sides)]
                for i in range(sides):
                    a = pts[i]; b = pts[(i + 1) % sides]
                    c.line(a[0], a[1], b[0], b[1], "A", min(3, 1 + lo), min(3, 1 + lo))
        # runes between rings
        if rev >= 1:
            for i in range(runes):
                a = -ang * 1.3 + TAU * i / runes
                rr = r * (1 + inner) / 2
                x = cx + math.cos(a) * rr; y = cy + math.sin(a) * rr * sy
                g = (i * 7 + seed) % 4
                idx = min(5, lo + 0)
                c.dot(x, y, "M", idx)
                if g == 0:
                    c.dot(x + 1, y, "M", idx + 1 if idx < 5 else 5)
                elif g == 1:
                    c.dot(x, y - 1, "M", min(5, idx + 1))
                elif g == 2:
                    c.dot(x - 1, y, "M", min(5, idx + 1)); c.dot(x + 1, y, "M", min(5, idx + 1))
        if mode == "once" and f == int(n * .35):
            c.put(c.disc(cx, cy, r * .3, sy), "M", thr=0.1, lo=0, hi=2)
    return fr


# ------------------------------------------------------------ vortex (loop)
def vortex_loop(W, H, n=8, cx=None, cy=None, r=None, sy=1.0, arms=3, twist=0.35, dark_core=True, seed=29, inward=True):
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    r = min(W, H) * .46 if r is None else r
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        dx = c.X - cx; dy = (c.Y - cy) / sy
        rr = np.hypot(dx, dy)
        th = np.arctan2(dy, dx)
        ph = TAU * f / n / arms * (1 if inward else -1)
        v = np.cos(arms * (th + twist * rr - ph * 1.0))
        fall = np.clip(1 - rr / r, 0, 1)
        heat = np.clip(v * .5 + .5, 0, 1) * fall ** .7 * 1.15
        c.put(heat, "M", thr=0.3, lo=0, hi=5, gamma=1.2)
        if dark_core:
            c.put(np.clip(1 - rr / (r * .22), 0, 1), "M", thr=0.01, lo=5, hi=5)
            c.put(c.ring(cx, cy, r * .24, 1.0, sy), "M", thr=0.3, lo=0, hi=1)
    return fr


# ------------------------------------------------------------ projectile (loop, facing right)
def projectile(W=32, H=16, n=6, head="orb", trail="flame", hx=None, hy=None, head_r=4.0, trail_len=20, seed=31, spin=False):
    hx = W - 7 if hx is None else hx
    hy = H / 2 if hy is None else hy
    nz = Noise(seed, 24, 8)
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        ph = TAU * f / n
        # ---- trail
        if trail == "flame":
            dx = c.X - hx; dy = c.Y - hy
            along = np.clip(-dx / trail_len, 0, 1)
            rad = head_r * (1 - along) ** .8 + .5
            body = np.where(dx <= 1, np.clip(1 - np.abs(dy - np.sin(c.X * .7 + ph) * along) / rad, 0, 1), 0)
            body *= (1 - along * .55) * (0.75 + .45 * nz(c.X / 3 + f * 4 / n * 6, c.Y / 3))
            c.put(body, "M", thr=0.16, lo=1, hi=5)
        elif trail == "glow":
            h, s = c.seg(hx, hy, hx - trail_len, hy, head_r * .7, .3)
            c.put(h * (1 - .5 * np.clip(s, 0, 1)) * (0.8 + .2 * np.sin(c.X * 1.1 + ph * 2)), "M", thr=0.16, lo=1, hi=5)
        elif trail == "line":
            c.line(hx - trail_len, hy, hx - head_r, hy, "M", 5, 2)
            c.line(hx - trail_len * .6, hy - 1, hx - head_r, hy - 1, "M", 5, 3)
        elif trail == "smoke":
            for i in range(5):
                d = 4 + ((i * 4.3 + f * 20 / n) % 18)
                c.put(c.disc(hx - d, hy + math.sin(i * 1.9) * 1.2, 1.2 + d * .08), "S", thr=0.2, lo=min(3, int(d / 6)), under=True)
        elif trail == "sparkle":
            for i in range(6):
                d = 4 + ((i * 3.7 + f * 22 / n) % 20)
                c.dot(hx - d, hy + math.sin(i * 2.3 + .5) * (1 + d * .15), "M", min(5, 1 + int(d / 5)))
        elif trail == "wave":
            for x in range(int(hx - trail_len), int(hx - head_r)):
                d = hx - x
                y = hy + math.sin(d * .5 - ph) * min(3, d * .2)
                if (int(d) + f) % 3 != 2:
                    c.dot(x, y, "M", min(5, 1 + int(d / 6)))
        elif trail == "zap":
            rr = np.random.default_rng(seed + f)
            px, py = hx - head_r, hy
            for i in range(5):
                nx_ = px - trail_len / 5; ny_ = hy + rr.uniform(-3, 3)
                c.line(px, py, nx_, ny_, "M", 1 + i // 2, 2 + i // 2)
                px, py = nx_, ny_
        # ---- head
        if head == "orb":
            pul = .35 * math.sin(ph)
            c.put(c.disc(hx, hy, head_r + .8 + pul), "M", thr=0.06, lo=0, hi=4, gamma=.8)
            c.put(c.disc(hx - .5, hy - .5, head_r * .45), "M", thr=0.05, lo=0, hi=0)
        elif head == "fire":
            c.put(c.disc(hx, hy, head_r + 1), "M", thr=0.12, lo=0, hi=3)
            c.put(c.disc(hx + .5, hy, head_r * .5), "M", thr=0.05, lo=0, hi=0)
        elif head == "shard":
            h = 1 - (np.abs(c.X - hx) / (head_r * 1.8) + np.abs(c.Y - hy) / (head_r * .7))
            c.put(np.clip(h, 0, 1), "M", thr=0.05, lo=0, hi=3)
            c.line(hx - head_r * 1.6, hy, hx + head_r * 1.6, hy, "M", 1, 0)
        elif head == "rock":
            D = np.clip(1 - np.hypot(c.X - hx, c.Y - hy) / (head_r + .6), 0, 1) * (0.8 + .4 * nz(c.X * .7, c.Y * .7))
            k = 1
            Ds = np.roll(np.roll(D, -k, 0), -k, 1)
            lit = np.clip((Ds - D) * 3 + .55, 0, 1)
            c.put(np.where(D > .15, .1 + lit * .9, 0), "M", thr=0.02, lo=1, hi=5)
        elif head == "blade":
            dx = c.X - hx; dy = c.Y - hy
            rr = np.hypot(dx + head_r * 1.5, dy)
            heat = np.where((dx > -head_r * 1.2) & (rr < head_r * 2.4) & (rr > head_r * 1.2), 1 - np.abs(rr - head_r * 2.0) / (head_r * .8), 0)
            c.put(np.clip(heat, 0, 1), "M", thr=0.1, lo=0, hi=3)
        elif head == "spear":
            c.line(hx - 14, hy, hx, hy, "M", 3, 1)
            c.line(hx - 14, hy + 1, hx - 2, hy + 1, "M", 4, 3)
            for i in range(4):
                c.line(hx + 4 - i, hy - (i * .7), hx + 4 - i, hy + (i * .7), "M", i // 2, i // 2 + 1)
        elif head == "arrow":
            c.line(hx - 12, hy, hx, hy, "A", 2, 1)
            c.dot(hx + 1, hy, "M", 0); c.dot(hx, hy - 1, "M", 2); c.dot(hx, hy + 1, "M", 2); c.dot(hx - 1, hy - 2 + 0, "M", 3); c.dot(hx - 1, hy + 2, "M", 3)
            c.dot(hx - 12, hy - 1, "M", 2); c.dot(hx - 12, hy + 1, "M", 2); c.dot(hx - 13, hy - 2, "M", 3); c.dot(hx - 13, hy + 2, "M", 3)
        elif head == "shuriken":
            a = ph / 2
            c.put(c.star(hx, hy, head_r + 1.5, head_r + 1.5, 1.4, rot=a), "M", thr=0.08, lo=1, hi=4)
            c.dot(hx, hy, "M", 5); c.dot(hx - 1, hy - 1, "M", 0)
        elif head == "bomb":
            c.put(c.disc(hx, hy + 1, head_r + .5), "M", thr=0.02, lo=3, hi=5)
            c.dot(hx - 2, hy - 1, "M", 1); c.dot(hx - 1, hy - 2, "M", 2)
            c.line(hx + 1, hy - head_r, hx + 3, hy - head_r - 2, "A", 3, 3)
            c.sparkle(hx + 3, hy - head_r - 3, 1 if f % 2 else 0, "A", 0)
        elif head == "bolt":
            c.put(c.disc(hx, hy, head_r + .5 + .5 * math.sin(ph * 2)), "M", thr=0.06, lo=0, hi=3)
            rr = np.random.default_rng(seed * 3 + f)
            for i in range(3):
                a = rr.uniform(0, TAU)
                c.line(hx, hy, hx + math.cos(a) * (head_r + 3), hy + math.sin(a) * (head_r + 3), "M", 1, 2)
        elif head == "skull":
            c.put(c.disc(hx, hy, head_r + 1.5), "M", thr=0.2, lo=3, hi=5)
            c.icon("skull", hx, hy)
        elif head == "leaf":
            c.icon("leaf", hx, hy, flip=f % 2 == 1)
        elif head == "note":
            c.icon("note", hx, hy + math.sin(ph) * 1.5)
    return fr


# ------------------------------------------------------------ dust trail for movement
def dash_dust(W, H, n=8, ground=None, x0=None, direction=-1, count=5, seed=37, lines=True):
    ground = H - 4 if ground is None else ground
    x0 = W * .7 if x0 is None else x0
    r = rng(seed)
    pf = [(r.uniform(0, 6), r.uniform(.7, 1.2), r.uniform(-1.5, 1.5)) for _ in range(count)]
    fr = frames_of(W, H, n)
    for f, c in enumerate(fr):
        k = f / max(1, n - 1)
        bl = []
        for i, (dl, s, yo) in enumerate(pf):
            t = f - i * .6
            if t < 0:
                continue
            kk = min(1, t / (n * .7))
            bl.append((x0 + direction * (i * 5 + kk * 8), ground - 2 - kk * 3 + yo * .5, (1.8 + 3 * ease_out(kk)) * s * (1 - max(0, kk - .75) * 2)))
        puff_layer(c, bl, "S", dissolve=max(0, k - .35) * 1.4, seed=seed + f)
        if lines and f < 4:
            for j, yy in enumerate((ground - 10, ground - 6, ground - 14)):
                L = 10 - f * 2
                xs = x0 + direction * (4 + f * 3 + j * 2)
                if L > 1:
                    c.line(xs, yy, xs + direction * L, yy, "M", 2 + f // 2, 4)
    return fr
