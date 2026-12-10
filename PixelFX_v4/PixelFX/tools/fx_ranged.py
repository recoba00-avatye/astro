"""Ranged parts: bow / arrows and guns / bullets / casings / muzzle flashes / impacts.

Projectile sprites face right with the pivot on the tip; the runtime rotates them
along the flight path (with acceleration, ground shadow, casings, recoil — see
pixel_fx.js / pixel_skill.js and the Godot equivalents).
"""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs
from fx_elements import paste


# ------------------------------------------------------------------ helpers
def arrow_body(c, tip, y, length=22, shaft="A", shaft_lo=2, head_idx=0, fletch_y=0, fletch_grp="M", fletch_idx=3, thick=1):
    """Arrow pointing right; tip at (tip, y)."""
    tail = tip - length
    # shaft (light top / dark bottom when thick)
    c.line(tail, y, tip - 3, y, shaft, shaft_lo, shaft_lo)
    if thick > 1:
        c.line(tail, y + 1, tip - 3, y + 1, shaft, min(3, shaft_lo + 1), min(3, shaft_lo + 1))
    # head
    c.dot(tip, y, "M", head_idx)
    c.dot(tip - 1, y, "M", head_idx); c.dot(tip - 1, y - 1, "M", head_idx + 1); c.dot(tip - 1, y + 1, "M", head_idx + 2)
    c.dot(tip - 2, y, "M", head_idx + 1); c.dot(tip - 2, y - 1, "M", head_idx + 2); c.dot(tip - 2, y + 1, "M", head_idx + 3)
    c.dot(tip - 3, y - 2, "M", head_idx + 3); c.dot(tip - 3, y + 2 + (thick > 1), "M", head_idx + 4)
    # fletching
    fy = fletch_y
    for i in range(4):
        c.dot(tail + i, y - 1 - (1 if i < 2 else 0) + fy, fletch_grp, fletch_idx)
        c.dot(tail + i, y + 1 + thick - 1 + (1 if i < 2 else 0) - fy, fletch_grp, fletch_idx + 1)
    c.dot(tail - 1, y - 2 + fy, fletch_grp, fletch_idx + 1); c.dot(tail - 1, y + 2 + thick - 1 - fy, fletch_grp, min(5, fletch_idx + 2))


def speed_lines(c, x0, x1, ys, f, n, idx=4, gap=7):
    for j, y in enumerate(ys):
        off = (f * gap // max(1, n // 2) + j * 3) % gap
        for x in range(int(x0) - off, int(x1), gap):
            if x0 - 1 <= x < x1:
                c.line(x, y, x + 2, y, "M", idx, idx)


def glow_trail(c, hx, hy, length, rad, f, n, nz, lo=1):
    dx = c.X - hx; dy = c.Y - hy
    along = np.clip(-dx / length, 0, 1)
    r = rad * (1 - along) ** .9 + .3
    body = np.where(dx <= 0, np.clip(1 - np.abs(dy - np.sin(c.X * .6 + TAU * f / n) * along * 1.2) / r, 0, 1), 0)
    body *= (1 - along * .6) * (0.7 + .5 * nz(c.X / 3 + f * 24 / n, c.Y / 3))
    c.put(body, "M", thr=0.18, lo=lo, hi=5)


def lying_casing(c, x, y, L, angle, body="A", body_idx=1, rim_idx=0):
    """Small casing segment of length L at angle (0 = lying flat)."""
    ca, sa = math.cos(angle), math.sin(angle)
    for i in range(L):
        px = x + (i - (L - 1) / 2) * ca; py = y + (i - (L - 1) / 2) * sa
        c.dot(px, py, body, body_idx if i < L - 1 else rim_idx)
        c.dot(px - sa, py + ca, body, min(3, body_idx + 1))


# ================================================================== ARROW / BOW
@effect("arrow_plain", "arrow", (32, 12), 16, "화살", "깃이 떨리는 기본 화살 + 속도선 (반복). 기준점 = 화살촉.", ["steel", "gold"],
        pivot=(29, 6), hit=-1, anchor="projectile", loop=True)
def arrow_plain():
    fr = frames_of(32, 12, 4)
    for f, c in enumerate(fr):
        speed_lines(c, 0, 8, (4, 8), f, 4, idx=4, gap=5)
        arrow_body(c, 29, 6, 22, fletch_y=(1 if f % 2 else 0), fletch_grp="A", fletch_idx=1)
    return fr


@effect("arrow_elem", "arrow", (40, 16), 16, "속성 화살", "불·얼음·독·번개·빛·어둠 기운을 두른 화살 (반복).", ["fire", "ice", "poison", "electric", "holy", "dark"],
        pivot=(36, 8), hit=-1, anchor="projectile", loop=True)
def arrow_elem():
    nz = Noise(801, 24, 8)
    r = rng(801)
    fr = frames_of(40, 16, 6)
    for f, c in enumerate(fr):
        glow_trail(c, 33, 8, 30, 4.2, f, 6, nz, lo=1)
        arrow_body(c, 36, 8, 22, shaft="M", shaft_lo=3, fletch_y=f % 2, fletch_grp="M", fletch_idx=2)
        for k in range(5):
            ph = (f / 6 + k / 5) % 1
            c.dot(32 - ph * 28, 8 + math.sin(k * 2.3 + ph * 6) * (1 + ph * 4), "M", 1 + int(ph * 3))
    return fr


@effect("arrow_spirit", "arrow", (40, 16), 16, "정령 화살", "빛으로 된 화살 + 리본 꼬리·반짝이 (반복).", ["arcane", "holy", "nature", "ice"],
        pivot=(36, 8), hit=-1, anchor="projectile", loop=True)
def arrow_spirit():
    fr = frames_of(40, 16, 6)
    for f, c in enumerate(fr):
        ph = TAU * f / 6
        for s in (-1, 1):
            for x in range(4, 30):
                d = 30 - x
                y = 8 + s * math.sin(d * .35 - ph) * min(3.5, d * .25)
                if (x + f) % 3 != 0:
                    c.dot(x, y, "M", min(5, 1 + d // 7))
        h, _ = c.seg(36, 8, 14, 8, 2.2, .4)
        c.put(h, "M", thr=0.15, lo=0, hi=2)
        arrow_body(c, 36, 8, 20, shaft="M", shaft_lo=1, fletch_y=0, fletch_grp="M", fletch_idx=1)
        for k in range(3):
            q = (f / 6 + k / 3) % 1
            c.sparkle(30 - q * 24, 8 + math.sin(k * 3.1) * 4, 1 if q < .5 else 0, "A", int(q * 2))
    return fr


@effect("arrow_bolt", "arrow", (28, 10), 16, "석궁 볼트", "짧고 굵은 석궁 화살 (반복).", ["steel", "fire"], pivot=(25, 5), hit=-1, anchor="projectile", loop=True)
def arrow_bolt():
    fr = frames_of(28, 10, 4)
    for f, c in enumerate(fr):
        speed_lines(c, 0, 8, (2, 8), f, 4, idx=4, gap=4)
        c.line(9, 5, 22, 5, "A", 2, 2); c.line(9, 6, 22, 6, "A", 3, 3)
        for i in range(4):
            c.line(25 - i, 5 - (i // 1) * .6, 25 - i, 6 + (i // 1) * .6, "M", min(5, i), min(5, i + 1))
        c.dot(25, 5, "M", 0)
        c.line(9, 3, 12, 4, "M", 3, 3); c.line(9, 8, 12, 7, "M", 4, 4)
    return fr


@effect("arrow_ballista", "arrow", (64, 16), 16, "발리스타 볼트", "창만 한 거대 화살 + 바람 고리 (반복).", ["steel", "holy"], pivot=(61, 8), hit=-1, anchor="projectile", loop=True)
def arrow_ballista():
    fr = frames_of(64, 16, 4)
    for f, c in enumerate(fr):
        for k in range(3):
            x = 8 + ((k * 14 + f * 4) % 40)
            c.put(c.ring(x, 8, 5.5 - k * .5, 1.2, 1.6), "M", thr=0.35, lo=3, hi=5)
        speed_lines(c, 0, 20, (2, 13), f, 4, idx=3, gap=6)
        c.line(14, 7, 54, 7, "A", 1, 1); c.line(14, 8, 54, 8, "A", 2, 2); c.line(14, 9, 54, 9, "A", 3, 3)
        for i in range(8):
            hw = i * .55
            c.line(61 - i, 8 - hw, 61 - i, 8 + hw, "M", min(5, i // 2), min(5, i // 2 + 2))
        c.dot(61, 8, "M", 0)
        for i in range(6):
            c.dot(14 + i, 6 - (i < 3), "M", 2); c.dot(14 + i, 10 + (i < 3), "M", 3)
    return fr


@effect("arrow_bomb", "arrow", (32, 14), 16, "폭탄 화살", "촉에 폭탄을 단 화살, 심지가 지직 (반복).", ["steel", "fire"], pivot=(29, 7), hit=-1, anchor="projectile", loop=True)
def arrow_bomb():
    fr = frames_of(32, 14, 4)
    for f, c in enumerate(fr):
        arrow_body(c, 29, 7, 22, fletch_y=f % 2, fletch_grp="A", fletch_idx=1)
        c.put(c.disc(23, 7, 3.3), "M", thr=0.02, lo=4, hi=5)
        c.dot(22, 6, "M", 2)
        c.line(22, 4, 20, 2, "A", 3, 3)
        c.sparkle(20, 1 + (f % 2), 1 if f % 2 else 0, "A", 0)
    return fr


@effect("bow_charge", "arrow", (32, 32), 18, "활 시위 모으기", "활 쪽으로 빛줄기가 모여들다 번쩍. 강한 사격 준비.", ["holy", "arcane", "fire", "electric", "steel"], hit=11)
def bow_charge():
    r = rng(811)
    lines = [(r.uniform(0, TAU), r.uniform(0, 4)) for _ in range(10)]
    fr = frames_of(32, 32, 13)
    for f, c in enumerate(fr):
        for (a, t0) in lines:
            t = f - t0
            if 0 <= t < 6:
                k = t / 5
                rr = 15 * (1 - k)
                x, y = 16 + math.cos(a) * rr, 16 + math.sin(a) * rr
                c.line(x, y, x + math.cos(a) * 4 * (1 - k), y + math.sin(a) * 4 * (1 - k), "M", 1, 3)
        if f < 11:
            c.put(c.disc(16, 16, 1.5 + f * .35 + .4 * math.sin(f * 1.7)), "M", thr=0.05, lo=0, hi=3)
            c.put(c.ring(16, 16, 9 - (f % 4) * 2, 1.0), "M", thr=0.35, lo=3, hi=5)
        if f == 11:
            c.put(c.star(16, 16, 15, 9, 1.4), "M", thr=0.1, lo=0, hi=2)
            c.put(c.disc(16, 16, 5), "M", thr=0.05, lo=0, hi=1)
        if f == 12:
            c.put(c.ring(16, 16, 10, 1.4), "M", thr=0.3, lo=2, hi=5)
    return fr


@effect("bow_release", "arrow", (32, 32), 24, "시위 놓기", "탁! 시위가 튕기며 섬광 + 링 + 앞으로 뻗는 속도선. 기준점 = 활.", ["steel", "gold", "arcane", "wind"],
        pivot=(10, 16), hit=0)
def bow_release():
    fr = frames_of(32, 32, 7)
    for f, c in enumerate(fr):
        bend = [3, -2, 1, 0, 0, 0, 0][f]
        for y in range(6, 27):
            k = (y - 16) / 10
            c.dot(9 + bend * (1 - k * k), y, "M", 1 if f < 2 else 3)
        if f < 3:
            c.put(c.star(11, 16, [8, 11, 6][f], [5, 7, 3][f], 1.2), "M", thr=0.12, lo=0, hi=2)
        if 1 <= f <= 4:
            c.put(c.ring(11, 16, 3 + f * 2.5, 1.2, 1.3), "M", thr=0.3, lo=f, hi=5)
        if f < 5:
            for j, y in enumerate((12, 16, 20)):
                x0 = 13 + f * 4 + j
                c.line(x0, y, x0 + 8 - f, y, "M", 1 + f // 2, 4)
    return fr


@effect("arrow_stuck", "arrow", (24, 24), 14, "꽂힌 화살", "빗나간 화살이 땅에 꽂혀 부르르 → 잠시 뒤 사라짐.", ["steel", "fire", "ice", "poison"],
        pivot=(15, 20), hit=0, anchor="feet")
def arrow_stuck():
    fr = frames_of(24, 24, 18)
    for f, c in enumerate(fr):
        wob = [0, 1.5, -1.2, .8, -.5, .2] + [0] * 12
        w = wob[f]
        dim = 0 if f < 13 else f - 12
        tipx, tipy = 15, 20
        tx, ty = 5 + w, 6
        steps = 13
        for i in range(steps):
            k = i / steps
            x = tipx + (tx - tipx) * k; y = tipy + (ty - tipy) * k
            c.dot(x, y, "A", min(3, 2 + dim // 2))
        c.dot(tx - 1, ty - 1, "M", min(5, 3 + dim)); c.dot(tx + 1, ty - 1, "M", min(5, 3 + dim)); c.dot(tx - 1, ty + 1, "M", min(5, 4 + dim))
        c.put(c.disc(15, 21, 4, .4), "S", thr=0.4, lo=2 if dim < 2 else 3)
        if f < 3:
            puff_layer(c, [(12 - f, 20 - f * .5, 1.5 + f * .5), (18 + f, 20 - f * .5, 1.5 + f * .5)], "S", seed=f)
    return fr


@effect("pierce_line", "arrow", (128, 16), 20, "관통 궤적", "화살·총알이 꿰뚫고 지나간 직선 충격파. 기준점 = 왼쪽 끝, 오른쪽으로.", ["wind", "holy", "steel", "electric"],
        pivot=(0, 8), hit=2, anchor="center")
def pierce_line():
    fr = frames_of(128, 16, 11)
    for f, c in enumerate(fr):
        head = min(128, (f + 1) * 36)
        tail = max(0, (f - 3) * 20)
        if head > tail:
            w = [1.2, 2, 2.6, 2.4, 2, 1.6, 1.2, .9, .6, .5, .4][f]
            h, s = c.seg(tail, 8, head, 8, w * .4, w)
            c.put(h, "M", thr=0.12, lo=0 if f < 4 else 2, hi=5)
            c.line(tail, 4, head - 6, 4, "M", 4, 3 if f < 5 else 4)
            c.line(tail, 12, head - 6, 12, "M", 4, 3 if f < 5 else 4)
        for k in range(4):
            x = 20 + k * 28
            t = f - k * .8
            if 0 <= t < 5 and x < head:
                c.put(c.ring(x, 8, 2 + t * 1.6, 1.0, 1.8), "M", thr=0.35, lo=1 + int(t), hi=5)
    return fr


@effect("arrow_impact", "arrow", (32, 32), 22, "화살 명중", "화살이 박히며 나무 파편·깃털·불꽃이 튐.", ["steel", "fire", "ice", "poison", "electric", "holy", "dark"], hit=0)
def arrow_impact():
    r = rng(831)
    chips = [Particle(16, 16, math.cos(a) * s, math.sin(a) * s - .8, int(r.integers(4, 7)), g=.32, drag=.9)
             for a, s in [(math.pi + r.uniform(-1.1, 1.1), r.uniform(1.6, 2.8)) for _ in range(7)]]
    fr = burst(32, 32, 8, flash=3.5, star=11, star_w=1.6, ring=(4, 11), sparks=6, spark_sp=(2, 3), seed=832)
    for f, c in enumerate(fr):
        for i, p in enumerate(chips):
            if p.alive:
                if i % 3 == 0:
                    c.dot(p.x, p.y, "M", 2 + int(p.k * 3)); c.dot(p.x + 1, p.y + 1, "M", 3 + int(p.k * 2))
                else:
                    c.line(p.x, p.y, p.x + 1.5, p.y - .8, "A", 2, 3)
                p.step()
    return fr


# ================================================================== GUN
def _muzzle(W, H, n, py, length, width, vents=False, ring=True, seed=0, smoke=True):
    r = rng(seed)
    fr = frames_of(W, H, n)
    bits = []
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.star(2 + length * .35, py, length * .45, width * .9, 1.6), "M", thr=0.08, lo=0, hi=2)
            c.put(c.disc(2.5, py, width * .55), "M", thr=0.05, lo=0, hi=0)
        elif f == 1:
            cone = c.lens(1, py, 1 + length, py, width, peak=.35)
            c.put(cone, "M", thr=0.06, lo=0, hi=4, gamma=.7)
            c.put(c.spiky(4, py, width * .5, width * 1.15, 7, .1), "M", thr=0.1, lo=0, hi=3)
            if vents:
                for s in (-1, 1):
                    c.put(c.lens(3, py, 3 + length * .3, py + s * width * 1.3, width * .4, peak=.3), "M", thr=0.12, lo=1, hi=4)
            c.put(c.disc(2.5, py, width * .5), "M", thr=0.05, lo=0, hi=0)
            for _ in range(4):
                a = r.uniform(-.7, .7)
                bits.append(Particle(4, py, math.cos(a) * r.uniform(2.5, 4), math.sin(a) * r.uniform(2.5, 4), 3, drag=.8))
        elif f == 2:
            c.put(c.lens(1, py, 1 + length * .6, py, width * .6, peak=.3), "M", thr=0.1, lo=1, hi=5)
            if ring:
                c.put(c.ring(4, py, width * .9, 1.0, 1.4), "M", thr=0.3, lo=2, hi=5)
        if smoke and f >= 2:
            k = (f - 2) / max(1, n - 3)
            puff_layer(c, [(4 + k * length * .5, py - k * 3, 1.5 + k * width * .45), (2 + k * length * .25, py + 1 - k * 2, 1.2 + k * width * .3)],
                       "S", dissolve=max(0, k - .35) * 1.6, seed=seed + f)
        for p in bits:
            if p.alive:
                draw_streak(c, p, "M", .8, 1 + int(p.k * 2), 3)
                p.step()
    return fr


@effect("muzzle_small", "gun", (24, 16), 30, "총구 섬광(권총)", "탕! 작은 총구 화염 + 연기 한 줌. 기준점 = 총구, 오른쪽으로.", ["fire", "steel", "electric"],
        pivot=(1, 8), hit=0, anchor="center")
def muzzle_small():
    return _muzzle(24, 16, 6, 8, 14, 3.5, seed=901)


@effect("muzzle_big", "gun", (40, 24), 30, "총구 섬광(소총·샷건)", "큰 원뿔 화염 + 옆 분출구 + 링 + 연기. 기준점 = 총구.", ["fire", "steel"],
        pivot=(1, 12), hit=0, anchor="center")
def muzzle_big():
    return _muzzle(40, 24, 8, 12, 28, 6.0, vents=True, seed=902)


@effect("muzzle_mg", "gun", (32, 20), 30, "총구 섬광(연사)", "기관총처럼 계속 바뀌는 총구 화염 (반복).", ["fire", "steel"], pivot=(1, 10), hit=-1, anchor="center", loop=True)
def muzzle_mg():
    fr = frames_of(32, 20, 3)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.lens(1, 10, 26, 10, 5, peak=.35), "M", thr=0.06, lo=0, hi=4, gamma=.7)
            c.put(c.spiky(4, 10, 3, 7, 6, .1), "M", thr=0.1, lo=0, hi=3)
        elif f == 1:
            c.put(c.star(9, 10, 10, 6, 1.5), "M", thr=0.08, lo=0, hi=3)
            for s in (-1, 1):
                c.put(c.lens(3, 10, 12, 10 + s * 7, 2, peak=.3), "M", thr=0.12, lo=1, hi=4)
        else:
            c.put(c.lens(1, 10, 16, 10, 3, peak=.3), "M", thr=0.08, lo=1, hi=4)
        c.put(c.disc(2.5, 10, 2.6), "M", thr=0.05, lo=0, hi=0)
    return fr


@effect("muzzle_laser", "gun", (32, 16), 28, "총구 섬광(에너지)", "에너지 고리 + 섬광 + 불티. 레이저·플라즈마 총.", ["electric", "blood", "nature", "arcane"],
        pivot=(1, 8), hit=0, anchor="center")
def muzzle_laser():
    fr = frames_of(32, 16, 7)
    r = rng(904)
    sp = []
    for f, c in enumerate(fr):
        if f < 2:
            c.put(c.disc(3, 8, 4 - f), "M", thr=0.05, lo=0, hi=1)
            c.put(c.star(8, 8, 12, 4, 1.2), "M", thr=0.12, lo=0, hi=2)
        if 1 <= f <= 5:
            for k in range(2):
                x = 5 + (f - 1) * 3 + k * 6
                c.put(c.ring(x, 8, 2.5 + (f - 1) * .8, 1.0, 2.4), "M", thr=0.3, lo=min(4, f - 1 + k), hi=5)
        if f == 1:
            for _ in range(6):
                a = r.uniform(-1, 1)
                sp.append(Particle(4, 8, math.cos(a) * r.uniform(2, 3.5), math.sin(a) * r.uniform(2, 3.5), 4, drag=.8))
        for p in sp:
            if p.alive:
                c.dot(p.x, p.y, "M", 1 + int(p.k * 3))
                p.step()
    return fr


@effect("muzzle_smoke", "gun", (32, 24), 14, "총구 연기", "쏜 뒤 총구에서 피어올라 흩어지는 연기.", ["smoke", "dark"], pivot=(2, 16), hit=-1, anchor="center")
def muzzle_smoke():
    fr = frames_of(32, 24, 12)
    for f, c in enumerate(fr):
        k = f / 11
        bl = [(4 + k * 14, 16 - k * 9, 2.4 + k * 4.2), (7 + k * 19, 15 - k * 6, 2 + k * 3.4), (3 + k * 8, 17 - k * 11, 1.8 + k * 3)]
        puff_layer(c, bl, "S", dissolve=max(0, k - .3) * 1.4, seed=905 + f)
    return fr


def _bullet(W, H, py, tail, core=1.6, ring=False, n=2, seed=0, body=False):
    fr = frames_of(W, H, n)
    hx = W - 3
    for f, c in enumerate(fr):
        h, s = c.seg(hx, py, hx - tail, py, core, .2)
        c.put(h * (1 - .4 * np.clip(s, 0, 1)), "M", thr=0.12, lo=0, hi=5)
        if body:
            c.line(hx - 6, py - 1, hx - 1, py - 1, "M", 1, 0)
            c.line(hx - 6, py, hx, py, "M", 2, 1)
            c.line(hx - 6, py + 1, hx - 1, py + 1, "M", 3, 2)
        else:
            c.dot(hx, py, "M", 0); c.dot(hx - 1, py, "M", 0)
        if ring:
            for k in range(3):
                x = hx - 10 - ((k * 11 + f * 5) % 30)
                c.put(c.ring(x, py, 2.5 + k * .6, 1.0, 2.0), "M", thr=0.35, lo=2 + k, hi=5)
        if f % 2:
            c.dot(hx - tail * .6, py - 1, "M", 3)
    return fr


@effect("bullet", "gun", (16, 6), 20, "총알", "작고 밝은 총알 (반복).", ["fire", "steel", "electric"], pivot=(13, 3), hit=-1, anchor="projectile", loop=True)
def bullet():
    return _bullet(16, 6, 3, 11, 1.4, seed=911)


@effect("bullet_tracer", "gun", (40, 6), 20, "예광탄", "길게 꼬리를 끄는 소총탄 (반복).", ["fire", "steel", "electric", "blood"], pivot=(37, 3), hit=-1, anchor="projectile", loop=True)
def bullet_tracer():
    return _bullet(40, 6, 3, 32, 1.3, seed=912)


@effect("bullet_heavy", "gun", (48, 12), 20, "대구경탄", "탄두 + 공기를 찢는 충격 고리. 저격·매그넘 (반복).", ["steel", "fire", "holy"], pivot=(45, 6), hit=-1, anchor="projectile", loop=True)
def bullet_heavy():
    return _bullet(48, 12, 6, 34, 2.2, ring=True, n=4, seed=913, body=True)


@effect("pellet", "gun", (8, 6), 20, "산탄알", "샷건 산탄 한 알 (반복).", ["fire", "steel"], pivot=(6, 3), hit=-1, anchor="projectile", loop=True)
def pellet():
    fr = frames_of(8, 6, 2)
    for f, c in enumerate(fr):
        c.line(1, 3, 5, 3, "M", 4, 2)
        c.dot(6, 3, "M", 0); c.dot(6, 2, "M", 1 if f else 2); c.dot(6, 4, "M", 2 if f else 1)
    return fr


@effect("rocket", "gun", (48, 16), 18, "로켓", "분사 화염과 연기를 뿜는 로켓, 가속도와 같이 (반복).", ["steel", "fire"], pivot=(45, 8), hit=-1, anchor="projectile", loop=True)
def rocket():
    nz = Noise(915, 24, 8)
    fr = frames_of(48, 16, 4)
    for f, c in enumerate(fr):
        for i in range(5):
            d = 4 + ((i * 4.2 + f * 5) % 20)
            c.put(c.disc(28 - d, 8 + math.sin(i * 1.7 + f) * 1.2, 1.4 + d * .12), "S", thr=0.2, lo=min(3, int(d / 6)), under=True)
        fl = c.lens(24, 8, 33 - (f % 2) * 2, 8, 3.2, peak=.75)
        c.put(fl * (0.8 + .3 * nz(c.X / 2 + f * 6, c.Y / 2)), "A", thr=0.15, lo=0)
        m = (c.X >= 32) & (c.X <= 42) & (np.abs(c.Y - 8) <= 2)
        c.code[m] = 1 + np.where(c.Y[m] < 8, 1, np.where(c.Y[m] < 9, 2, 3))
        for i in range(3):
            c.line(43 + i, 8 - (2 - i * .7), 43 + i, 8 + (2 - i * .7), "M", 1 + i, 2 + i)
        c.dot(45, 8, "M", 0)
        c.line(32, 4, 35, 6, "M", 4, 4); c.line(32, 12, 35, 10, "M", 4, 4)
        c.line(37, 7, 41, 7, "M", 0, 0)
    return fr


@effect("grenade", "gun", (12, 12), 16, "수류탄", "빙글빙글 도는 수류탄 (반복). arc 로 포물선 던지기.", ["smoke", "nature", "steel"], pivot=(6, 6), hit=-1, anchor="projectile", loop=True)
def grenade():
    fr = frames_of(12, 12, 4)
    for f, c in enumerate(fr):
        c.put(c.disc(6, 6.5, 4.2), "M", thr=0.02, lo=3, hi=5)
        a = TAU * f / 4
        c.dot(6 + math.cos(a) * 2, 6.5 + math.sin(a) * 2, "M", 1)
        c.dot(6 + math.cos(a + math.pi) * 2.5, 6.5 + math.sin(a + math.pi) * 2.5, "M", 5)
        tx, ty = 6 + math.cos(a - 1.2) * 4.5, 6.5 + math.sin(a - 1.2) * 4.5
        c.dot(tx, ty, "A", 1); c.dot(tx + math.cos(a - 1.2), ty + math.sin(a - 1.2), "A", 2)
    return fr


@effect("energy_bolt", "gun", (32, 10), 20, "레이저탄", "길쭉하게 빛나는 에너지 탄 (반복).", ["electric", "blood", "nature", "arcane"], pivot=(29, 5), hit=-1, anchor="projectile", loop=True)
def energy_bolt():
    fr = frames_of(32, 10, 2)
    for f, c in enumerate(fr):
        h, s = c.seg(29, 5, 6, 5, 3.0 + f * .3, 1.2)
        c.put(h, "M", thr=0.08, lo=0, hi=4, gamma=.7)
        c.line(10, 5, 28, 5, "M", 0, 0)
        c.line(0, 5, 6, 5, "M", 4, 3)
    return fr


@effect("plasma_ball", "gun", (32, 20), 16, "플라즈마탄", "지지직거리는 큰 플라즈마 구슬 + 꼬리 (반복).", ["arcane", "electric", "nature"], pivot=(24, 10), hit=-1, anchor="projectile", loop=True)
def plasma_ball():
    from fx_elements import bolt_points, draw_bolt
    nz = Noise(918, 24, 8)
    fr = frames_of(32, 20, 6)
    for f, c in enumerate(fr):
        glow_trail(c, 22, 10, 22, 5.5, f, 6, nz, lo=1)
        c.put(c.disc(24, 10, 6.5 + .5 * math.sin(f * TAU / 6)), "M", thr=0.05, lo=0, hi=3, gamma=.8)
        c.put(c.disc(23, 9, 2.5), "M", thr=0.05, lo=0, hi=0)
        r = rng(9180 + f)
        for _ in range(2):
            a = r.uniform(0, TAU)
            draw_bolt(c, bolt_points(24 + math.cos(a) * 4, 10 + math.sin(a) * 4, 24 + math.cos(a) * 10, 10 + math.sin(a) * 8, 3, 1.5, r), 1, 3, thick=False)
    return fr


def _casing(W, H, L, shell=False):
    fr = frames_of(W, H, 4)
    angles = [0, math.pi / 4, math.pi / 2, 3 * math.pi / 4]
    for f, c in enumerate(fr):
        a = angles[f]
        ca, sa = math.cos(a), math.sin(a)
        for i in range(L):
            px = W / 2 + (i - (L - 1) / 2) * ca; py = H / 2 + (i - (L - 1) / 2) * sa
            if shell:
                grp, idx = ("A", 1) if i >= L - 2 else ("M", 2)
            else:
                grp, idx = ("A", 1 if i < L - 1 else 0)
            c.dot(px, py, grp, idx)
            c.dot(px - sa, py + ca, grp, min(3, idx + 2) if grp == "A" else min(5, idx + 2))
    return fr


@effect("casing_pistol", "gun", (8, 8), 20, "탄피(권총)", "빙글 도는 권총 탄피 (반복). 첫 프레임 = 바닥에 누운 모양.", ["gold", "steel"], hit=-1, anchor="center", loop=True)
def casing_pistol():
    return _casing(8, 8, 3)


@effect("casing_rifle", "gun", (10, 10), 20, "탄피(소총)", "빙글 도는 긴 소총 탄피 (반복).", ["gold", "steel"], hit=-1, anchor="center", loop=True)
def casing_rifle():
    return _casing(10, 10, 5)


@effect("casing_shell", "gun", (10, 10), 20, "탄피(샷건)", "빙글 도는 빨간 샷건 탄피 (반복).", ["blood", "nature", "mana"], hit=-1, anchor="center", loop=True)
def casing_shell():
    return _casing(10, 10, 6, shell=True)


@effect("bullet_spark", "gun", (24, 24), 24, "도탄 불꽃", "총알이 갑옷·쇠에 맞아 튀는 불꽃.", ["fire", "steel", "electric"], hit=0)
def bullet_spark():
    return burst(24, 24, 7, flash=2.5, star=7, star_w=1.2, ring=(3, 8), sparks=8, spark_sp=(2, 3.4), spark_g=.35, spark_life=(3, 6), seed=941)


@effect("bullet_dust", "gun", (32, 24), 22, "착탄 흙먼지", "빗나간 총알이 바닥에 맞아 흙이 튀고 먼지가 핌.", ["earth", "rock", "water"], pivot=(16, 20), hit=0, anchor="feet")
def bullet_dust():
    r = rng(942)
    bits = [Particle(16, 19, r.uniform(-1.2, 1.2), r.uniform(-3, -1.6), int(r.integers(4, 7)), g=.4) for _ in range(7)]
    fr = frames_of(32, 24, 9)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(16, 20, 3, .5), "M", thr=0.05, lo=0, hi=2)
        if f >= 1:
            k = (f - 1) / 7
            puff_layer(c, [(16 - 2 - k * 5, 18 - k * 4, 1.5 + k * 3), (16 + 2 + k * 4, 18 - k * 5, 1.5 + k * 2.6)], "S", dissolve=max(0, k - .4) * 1.6, seed=942 + f)
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3))
                p.step()
    return fr


@effect("sniper_impact", "gun", (48, 48), 20, "저격 착탄", "강한 섬광 + 집중선 + 충격파 + 파편. 저격·매그넘 명중.", ["steel", "fire", "holy"], hit=0)
def sniper_impact():
    fr = burst(48, 48, 10, flash=6, star=22, star_w=2.0, ring=(8, 21), sparks=10, spark_sp=(3, 4.5), debris=6, seed=943)
    for f, c in enumerate(fr):
        if 1 <= f <= 4:
            for i in range(12):
                a = TAU * i / 12 + .1
                r0 = 10 + f * 3; r1 = min(23, r0 + 7 - f)
                c.line(24 + math.cos(a) * r0, 24 + math.sin(a) * r0, 24 + math.cos(a) * r1, 24 + math.sin(a) * r1, "M", 1 + f // 2, 4)
    return fr


@effect("laser_hit", "gun", (32, 32), 22, "레이저 명중", "에너지가 튀고 링이 퍼짐.", ["electric", "blood", "nature", "arcane"], hit=0)
def laser_hit():
    return burst(32, 32, 8, flash=4, star=0, shape_kind="circle", ring=(5, 13), sparks=8, spark_kind="dot2", spark_sp=(1.8, 2.8), spark_g=.15, sparkles=3, seed=944)


@effect("beam_shot", "gun", (128, 24), 20, "관통 빔", "총구에 빛이 모였다가 화면을 가르는 빔. 레일건·관통 레이저. 기준점 = 총구.", ["electric", "arcane", "blood", "holy"],
        pivot=(0, 12), hit=3, anchor="center")
def beam_shot():
    nz = Noise(945, 32, 8)
    fr = frames_of(128, 24, 12)
    for f, c in enumerate(fr):
        if f < 3:
            c.put(c.disc(3, 12, 2 + f * 1.5), "M", thr=0.05, lo=0, hi=3)
            for i in range(5):
                a = TAU * (i / 5 + f * .1)
                rr = 9 - f * 3
                c.dot(3 + math.cos(a) * rr, 12 + math.sin(a) * rr, "M", 1)
        else:
            k = f - 3
            w = [6, 5, 4.6, 4, 3.2, 2.4, 1.6, 1.0, .6][k]
            band = np.clip(1 - np.abs(c.Y - 12) / w, 0, 1) * (0.85 + .25 * nz(c.X / 4 - f * 3, c.Y / 2))
            c.put(band, "M", thr=0.1, lo=0 if k < 4 else 1, hi=5)
            if k < 5:
                c.put(c.disc(2, 12, w + 2), "M", thr=0.05, lo=0, hi=2)
                c.line(0, 12, 127, 12, "M", 0, 0)
            if k < 3:
                for j in range(4):
                    x = 16 + j * 30 + k * 6
                    c.put(c.ring(x, 12, w + 2, 1.0, 1.8), "M", thr=0.3, lo=2, hi=5)
    return fr
