"""v4: more rewards + a UI / text-pop category, aiming to cover what most games need."""
import math
import numpy as np
from pxcore import Canvas, Particle
from registry import effect
from recipes import TAU, rng, ease_out, frames_of, shape, burst, pillar, puff_layer
from kit import (dim, paste, stamp, radial_lines, rrect_ring, rrect_fill, rrect_sd, draw_text, text_pop, text_mask, sched,
                 ease_in)

COIN = ["coin0", "coin1", "coin2", "coin3", "coin2", "coin1"]


# ================================================================== REWARD
@effect("coin_fly", "reward", (64, 64), 18, "동전 수집", "동전이 튀어나왔다가 오른쪽 위(재화 표시줄)로 줄지어 빨려감. 기준점 = 획득 위치.",
        ["gold", "steel", "fire"], pivot=(20, 50), hit=14, anchor="screen")
def coin_fly():
    r = rng(701)
    coins = [(r.uniform(-1, 1), r.uniform(-1.3, -.6), i * .7) for i in range(8)]
    fr = frames_of(64, 64, 20)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(20, 50, 6), "M", thr=0.05, lo=0, hi=2)
        for i, (vx, vy, d) in enumerate(coins):
            t = f - d * .5
            if t < 0:
                continue
            if t < 5:
                k = ease_out(t / 5)
                x = 20 + vx * 12 * k; y = 50 + vy * 14 * k
            else:
                k = min(1, (t - 5) / 7)
                if k >= 1:
                    continue
                x0 = 20 + vx * 12; y0 = 50 + vy * 14
                x = x0 + (60 - x0) * ease_in(k); y = y0 + (4 - y0) * k ** .7
            c.icon(COIN[(i + f) % 6], x, y)
        if f >= 11 and f % 2 == 0:
            c.sparkle(60, 4, 2 if f % 4 == 0 else 1, "M", 0)
    return fr


@effect("coin_rain", "reward", (64, 64), 18, "동전 비", "위에서 동전이 우수수 쏟아져 바닥에 튐. 잭팟·대박.", ["gold", "steel"], pivot=(32, 56), hit=-1, anchor="screen")
def coin_rain():
    r = rng(702)
    cs = [[r.uniform(6, 58), r.uniform(-60, -4), r.uniform(-.4, .4), r.uniform(1.5, 2.5), int(r.integers(0, 6)), 0] for _ in range(16)]
    fr = frames_of(64, 64, 22)
    for f, c in enumerate(fr):
        for co in cs:
            co[0] += co[2]; co[1] += co[3]; co[3] += .35
            if co[1] > 56 and co[3] > 0:
                co[1] = 56; co[3] = -co[3] * .4; co[5] += 1
            if co[1] > -6:
                c.icon(COIN[(co[4] + f) % 6] if co[5] < 2 else "coin0", co[0], co[1], dim=max(0, f - 19))
        if f % 3 == 0:
            c.sparkle(r.uniform(8, 56), r.uniform(30, 56), 1, "M", 0)
    return fr


@effect("gem_burst", "reward", (48, 48), 18, "보석 폭발", "보석이 사방으로 팡 튀어 반짝이며 떨어짐.", ["arcane", "blood", "ice", "nature", "gold"], pivot=(24, 34), hit=0)
def gem_burst():
    r = rng(703)
    gs = [Particle(24, 30, math.cos(a) * s, math.sin(a) * s - 2, 14, g=.32, drag=.96) for a, s in [(-math.pi / 2 + r.uniform(-1.3, 1.3), r.uniform(1.6, 2.8)) for _ in range(6)]]
    fr = frames_of(48, 48, 16)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 30, 7), "M", thr=0.05, lo=0, hi=2)
        if f in (1, 2):
            c.put(c.ring(24, 30, 6 + f * 5, 1.5), "M", thr=0.3, lo=f, hi=5)
        for i, p in enumerate(gs):
            if p.alive:
                if p.y > 42 and p.vy > 0:
                    p.vy *= -.4
                c.icon("gem", p.x, p.y, dim=max(0, int(p.k * 4) - 1))
                if (f + i) % 5 == 0:
                    c.sparkle(p.x + 3, p.y - 3, 1, "M", 0)
                p.step()
    return fr


@effect("key_get", "reward", (32, 32), 14, "열쇠 획득", "열쇠가 퐁 떠오르며 반짝. 문·상자 열쇠 획득.", ["gold", "steel", "arcane"], pivot=(16, 24), hit=0)
def key_get():
    fr = frames_of(32, 32, 14)
    for f, c in enumerate(fr):
        y = 24 - ease_out(min(1, f / 6)) * 10 + (math.sin(f) * .6 if f > 6 else 0)
        if f < 3:
            c.put(c.ring(16, 24, 4 + f * 3, 1.3), "M", thr=0.3, lo=1 + f, hi=5)
        c.icon("key", 16, y, dim=max(0, f - 11), scale=2)
        if f in (5, 8, 11):
            c.sparkle(22 - (f % 2) * 10, y - 3, 2 if f == 8 else 1, "M", 0)
    return fr


@effect("potion_get", "reward", (32, 32), 14, "물약 획득", "물약이 통 튀어 오르며 거품이 보글. 회복·마나 물약.", ["blood", "mana", "heal", "arcane", "gold"], pivot=(16, 26), hit=0)
def potion_get():
    r = rng(705)
    fr = frames_of(32, 32, 14)
    bub = []
    for f, c in enumerate(fr):
        y = 22 - [0, 5, 8, 9, 8, 6, 3, 0, 1, 2, 2, 1, 0, 0][f]
        c.icon("potion", 16, y, dim=max(0, f - 12), scale=2)
        if f % 2 == 0 and f < 11:
            bub.append(Particle(16 + r.uniform(-3, 3), y - 8, r.uniform(-.2, .2), -r.uniform(.6, 1.0), 6))
        for p in bub:
            if p.alive:
                shape(c, "bubble" if p.k < .5 else "dot", p.x, p.y, p.k, "M", 1)
                p.step()
        if f == 0:
            c.put(c.ring(16, 26, 6, 1.3, .5), "M", thr=0.3, lo=1, hi=4)
    return fr


@effect("chest_open", "reward", (48, 48), 14, "보물상자 열림", "상자가 덜컹거리다 탁 열리며 빛과 동전이 솟음.", ["gold", "arcane", "holy"], pivot=(24, 40), hit=6)
def chest_open():
    r = rng(706)
    coins = []
    fr = frames_of(48, 48, 20)
    for f, c in enumerate(fr):
        if f < 6:
            jx = [0, -1, 1, -1, 1, 0][f]
            c.icon("chest", 24 + jx, 34, scale=2)
            continue
        g = f - 6
        k = min(1, g / 3) * (1 if g < 10 else max(0, 1 - (g - 10) / 4))
        th = np.arctan2(c.Y - 28, c.X - 24)
        up = (th < -.35) & (th > -math.pi + .35)
        rays = np.clip(np.cos(th * 7 + g * .25) * 1.5 - .5, 0, 1)
        rr = np.hypot(c.X - 24, c.Y - 28)
        c.put(np.where(up, rays * np.clip(1 - rr / (26 * k + 1), 0, 1) * k, 0), "M", thr=0.15, lo=0, hi=3)
        c.icon("chest_open", 24, 34, scale=2)
        if g == 0:
            c.put(c.disc(24, 27, 8, .5), "M", thr=0.05, lo=0, hi=1)
            for _ in range(6):
                a = -math.pi / 2 + r.uniform(-.8, .8)
                coins.append(Particle(24 + r.uniform(-4, 4), 26, math.cos(a) * 1.6, math.sin(a) * 3.4, 12, g=.3))
        for i, p in enumerate(coins):
            if p.alive:
                c.icon(COIN[(i + f) % 6], p.x, p.y)
                p.step()
        if g % 3 == 1:
            c.sparkle(24 + r.uniform(-14, 14), r.uniform(6, 24), 1, "A", 0)
    return fr


@effect("gift_open", "reward", (48, 48), 16, "선물 열기", "선물 상자가 흔들리다 펑 터지며 색종이와 별. 이벤트·우편 보상.", ["pink", "gold", "heal", "arcane"], pivot=(24, 38), hit=6)
def gift_open():
    r = rng(707)
    bits = []
    fr = frames_of(48, 48, 18)
    for f, c in enumerate(fr):
        if f < 6:
            c.icon("gift", 24 + [0, -1, 1, -1, 1, 0][f], 32 - (f == 5) * 2, scale=2)
            continue
        g = f - 6
        if g == 0:
            c.put(c.disc(24, 30, 10), "M", thr=0.05, lo=0, hi=1)
            for _ in range(22):
                a = r.uniform(-math.pi * .95, -math.pi * .05); sp = r.uniform(1.5, 3.4)
                bits.append(Particle(24, 28, math.cos(a) * sp, math.sin(a) * sp, int(r.integers(8, 12)), g=.18, drag=.95, kind=int(r.integers(0, 3))))
        if g in (1, 2):
            c.put(c.ring(24, 30, 8 + g * 6, 1.6), "M", thr=0.3, lo=g, hi=5)
        for p in bits:
            if p.alive:
                if p.kind == 0:
                    c.dot(p.x, p.y, "A", 1, 2)
                elif p.kind == 1:
                    c.dot(p.x, p.y, "M", 2, 2)
                else:
                    shape(c, "star", p.x, p.y, p.k, "M", 0)
                p.step()
    return fr


@effect("drop_beam", "reward", (32, 80), 12, "드랍 빛기둥", "떨어진 아이템 위로 솟는 가는 빛기둥 + 반짝이 (반복). 색 = 등급 (강철 일반·회복 고급·마나 희귀·비전 영웅·금 전설·피 신화).",
        ["steel", "heal", "mana", "arcane", "gold", "blood"], pivot=(16, 74), hit=-1, anchor="feet", loop=True)
def drop_beam():
    r = rng(708)
    pts = [(r.uniform(-4, 4), r.random(), r.uniform(.6, 1.2)) for _ in range(7)]
    fr = frames_of(32, 80, 10)
    for f, c in enumerate(fr):
        ph = f / 10
        wob = .25 * math.sin(ph * TAU)
        h = np.clip(1 - np.abs(c.X - 16) / (2.6 + wob), 0, 1) * np.clip((c.Y - 4) / 70, 0, 1) ** .6 * (c.Y < 75)
        c.put(h, "M", thr=0.2, lo=0, hi=4)
        c.put(np.clip(1 - np.abs(c.X - 16) / 1.0, 0, 1) * (c.Y > 20) * (c.Y < 75), "M", thr=0.4, lo=0, hi=0)
        c.put(c.ring(16, 74, 7 + 1.2 * math.sin(ph * TAU), 1.2, .35), "M", thr=0.25, lo=1, hi=4)
        for (dx, p0, sp) in pts:
            p = (p0 + ph * round(sp * 2)) % 1
            shape(c, "plus" if p < .7 else "dot", 16 + dx, 72 - p * 60, p, "M", 0)
    return fr


@effect("gacha_flash", "reward", (96, 96), 16, "뽑기 섬광", "가운데 카드가 빛나며 빛살이 돌고, 하얗게 번쩍 → 별이 터짐. 가챠·소환 결과.",
        ["gold", "arcane", "holy", "blood"], pivot=(48, 48), hit=8, anchor="screen", tags=["shake"])
def gacha_flash():
    r = rng(709)
    stars = []
    fr = frames_of(96, 96, 20)
    for f, c in enumerate(fr):
        k = min(1, f / 6)
        th = np.arctan2(c.Y - 48, c.X - 48) + f * .12
        rays = np.clip(np.cos(th * 8) * 1.8 - .8, 0, 1)
        rr = np.hypot(c.X - 48, c.Y - 48)
        if f < 8:
            c.put(rays * np.clip(1 - rr / (46 * k + 1), 0, 1) * k, "M", thr=0.18, lo=1, hi=4)
            c.icon("card", 48, 48 + math.sin(f) * 1, scale=3)
            c.put(c.ring(48, 48, 30 - f * 3, 1.4), "M", thr=0.3, lo=1, hi=3)
        elif f == 8:
            c.put(c.disc(48, 48, 46), "M", thr=0.02, lo=0, hi=1)
        else:
            g = f - 9
            c.put(rays * np.clip(1 - rr / 46, 0, 1) * max(0, 1 - g / 10), "M", thr=0.25, lo=1, hi=5)
            c.icon("card", 48, 48, scale=3)
            if g == 0:
                for i in range(10):
                    a = TAU * i / 10 + .2; sp = r.uniform(3, 4.4)
                    stars.append(Particle(48, 48, math.cos(a) * sp, math.sin(a) * sp, 9, drag=.85))
            if g < 4:
                c.put(c.ring(48, 48, 14 + g * 9, 2 - g * .3), "M", thr=0.3, lo=g, hi=5)
            for p in stars:
                if p.alive:
                    c.icon("star", p.x, p.y, dim=max(0, int(p.k * 4) - 1))
                    p.step()
    return fr


@effect("card_flip", "reward", (32, 48), 16, "카드 뒤집기", "카드가 옆으로 뒤집히며 반짝이는 앞면이 나타남.", ["gold", "arcane", "holy", "steel"], pivot=(16, 24), hit=5, anchor="screen")
def card_flip():
    fr = frames_of(32, 48, 12)
    widths = [22, 18, 12, 6, 2, 6, 12, 18, 22, 22, 22, 22]
    for f, c in enumerate(fr):
        w = widths[f]
        back = f < 4
        c.put(rrect_fill(c, 16, 24, w, 34, 2), "M", thr=0.01, lo=3 if back else 1, hi=4 if back else 2)
        c.put(rrect_ring(c, 16, 24, w, 34, 2, 1.1), "M", thr=0.3, lo=5, hi=5)
        if back and w > 8:
            c.put(c.star(16, 24, w * .3, 8, 1.2), "A", thr=0.2, lo=1, hi=3)
        if not back and w > 10:
            c.icon("star", 16, 24, scale=1 if w < 20 else 2)
        if f >= 8:
            sh = (f - 8) * 10 - 8
            m = rrect_sd(c, 16, 24, w, 34, 2) < -1
            band = (c.X + c.Y * .5 - 16 - sh)
            c.put(np.where(m & (band >= 0) & (band < 3), 1.0, 0), "M", thr=0.5, lo=0, hi=0)
        if f == 5:
            c.sparkle(16, 6, 2, "M", 0); c.sparkle(16, 42, 2, "M", 0)
    return fr


@effect("star_rating", "reward", (64, 32), 14, "별점 (3개)", "별 3개가 차례로 쾅쾅쾅 박히며 반짝. 스테이지 평가.", ["gold", "holy", "pink"], pivot=(32, 16), hit=-1, anchor="screen")
def star_rating():
    fr = frames_of(64, 32, 18)
    xs = [14, 32, 50]
    for f, c in enumerate(fr):
        for i, x in enumerate(xs):
            t = f - i * 4
            y = 16 - (i == 1) * 2
            if t < 0:
                c.icon("star", x, y, dim=3)
                continue
            sc = 3 if t == 0 else 2
            c.icon("star", x, y, scale=sc)
            if t in (1, 2):
                radial_lines(c, x, y, 9 + t * 2, 12 + t * 3, 8, rot=.2, grp="A", i0=t, i1=3)
            if t == 3:
                c.sparkle(x + 7, y - 7, 1, "M", 0)
    return fr


@effect("crown_get", "reward", (32, 32), 14, "왕관", "왕관이 쿵 내려앉고 보석이 반짝. 1등·랭킹·VIP.", ["gold", "steel", "arcane"], pivot=(16, 22), hit=3, anchor="head")
def crown_get():
    fr = frames_of(32, 32, 14)
    for f, c in enumerate(fr):
        y = [4, 10, 16, 19, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18][f]
        c.icon("crown", 16, y, scale=2 if f >= 3 else 1)
        if f == 3:
            radial_lines(c, 16, y, 11, 15, 10, grp="A", i0=0, i1=2, sy=.6)
        if f in (6, 10):
            c.sparkle(16 + (5 if f == 6 else -6), y - 6, 2, "M", 0)
    return fr


@effect("trophy_win", "reward", (48, 48), 14, "트로피", "트로피가 솟아오르고 뒤에서 빛살이 돌며 반짝. 승리·업적.", ["gold", "steel", "earth"], pivot=(24, 40), hit=4, anchor="screen")
def trophy_win():
    fr = frames_of(48, 48, 16)
    for f, c in enumerate(fr):
        y = 40 - ease_out(min(1, f / 5)) * 16
        th = np.arctan2(c.Y - y, c.X - 24) + f * .1
        rr = np.hypot(c.X - 24, c.Y - y)
        if f >= 3:
            c.put(np.clip(np.cos(th * 6) * 1.5 - .5, 0, 1) * np.clip(1 - rr / 22, 0, 1), "A", thr=0.2, lo=1, hi=3)
        c.icon("trophy", 24, y, scale=2)
        if f in (5, 9, 13):
            c.sparkle(24 + [-9, 10, -6][(f - 5) // 4], y - 9, 2, "M", 0)
    return fr


@effect("medal_get", "reward", (32, 32), 12, "메달", "메달이 흔들리며 반짝 (반복). 업적 달성.", ["gold", "steel", "earth"], pivot=(16, 14), hit=-1, anchor="screen", loop=True)
def medal_get():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        x = 16 + round(1.5 * math.sin(TAU * f / 8))
        c.icon("medal", x, 16, scale=2)
        if f == 2:
            c.sparkle(x + 5, 14, 2, "M", 0)
    return fr


@effect("fireworks", "reward", (96, 96), 16, "불꽃놀이", "불꽃 세 발이 솟아 동그랗게 터지고 반짝이며 떨어짐. 승리·축하.", ["gold", "pink", "heal", "arcane"], pivot=(48, 90), hit=-1, anchor="screen")
def fireworks():
    r = rng(714)
    shells = [(24, 34, 0, "M"), (70, 26, 5, "A"), (50, 46, 10, "M")]
    sparks = []
    fr = frames_of(96, 96, 28)
    for f, c in enumerate(fr):
        for (x, y, t0, grp) in shells:
            t = f - t0
            if 0 <= t < 5:
                yy = 92 - (92 - y) * ease_out(t / 5)
                c.line(x, yy, x, yy + 6, "M", 1, 4)
                c.dot(x, yy, "M", 0)
            if t == 5:
                c.put(c.disc(x, y, 7), "M", thr=0.05, lo=0, hi=1)
                for i in range(24):
                    a = TAU * i / 24; sp = 2.6 + (i % 3) * .5
                    sparks.append((Particle(x, y, math.cos(a) * sp, math.sin(a) * sp, 12, g=.06, drag=.9), grp))
        for p, grp in sparks:
            if p.alive:
                if p.k < .45:
                    c.line(p.x - p.vx * 1.6, p.y - p.vy * 1.6, p.x, p.y, grp, 2, 0)
                    c.dot(p.x, p.y, grp, 0, 2 if grp == "M" else 1)
                else:
                    shape(c, "plus" if p.k < .75 else "dot", p.x, p.y, p.k * .7, grp, 0)
                p.step()
    return fr


@effect("energy_refill", "reward", (32, 32), 14, "에너지 충전", "번개 아이콘 둘레의 링이 차오르고 팡. 행동력·스태미나 회복.", ["gold", "electric", "heal"], pivot=(16, 16), hit=8, anchor="screen")
def energy_refill():
    fr = frames_of(32, 32, 14)
    for f, c in enumerate(fr):
        k = min(1, f / 8)
        th = (np.arctan2(c.Y - 16, c.X - 16) + math.pi / 2) % TAU
        c.put(c.ring(16, 16, 11, 1.3) * (th <= k * TAU), "M", thr=0.25, lo=1, hi=3)
        c.put(c.ring(16, 16, 11, 1.0) * (th > k * TAU), "M", thr=0.3, lo=4, hi=5)
        c.icon("bolt", 16, 16, scale=2, dim=0 if f >= 8 else 1)
        if f == 8:
            radial_lines(c, 16, 16, 12, 15, 8, grp="A", i0=0, i1=2)
        if f == 10:
            c.put(c.ring(16, 16, 14, 1.2), "M", thr=0.3, lo=2, hi=5)
    return fr


@effect("rank_up", "reward", (48, 64), 16, "랭크 업", "겹화살표가 연달아 솟고 메달이 번쩍. 등급·티어 상승.", ["gold", "arcane", "heal", "mana"], pivot=(24, 58), hit=8, anchor="feet")
def rank_up():
    fr = frames_of(48, 64, 18)
    for f, c in enumerate(fr):
        for i in range(3):
            t = f - i * 2
            if 0 <= t < 9:
                y = 56 - t * 5
                d = max(0, t - 6)
                for s in (-1, 1):
                    c.line(24, y - 6, 24 + s * 9, y, "M", d, min(5, 2 + d))
                    c.line(24, y - 5, 24 + s * 9, y + 1, "M", min(5, 2 + d), min(5, 4 + d))
        if f >= 8:
            c.icon("medal", 24, 18, scale=2, dim=max(0, f - 16))
        if f == 8:
            c.put(c.disc(24, 18, 12), "M", thr=0.05, lo=0, hi=1)
        if f in (9, 10):
            radial_lines(c, 24, 18, 12 + (f - 9) * 3, 17 + (f - 9) * 4, 10, grp="A", i0=f - 9, i1=3)
    return fr


# ================================================================== UI
@effect("ui_btn_press", "ui", (48, 24), 24, "버튼 눌림", "버튼 테두리가 꾹 눌렸다 퍼지는 빛. 버튼 탭 피드백 (버튼 크기에 맞춰 scale).",
        ["holy", "gold", "steel", "heal", "pink"], pivot=(24, 12), hit=0, anchor="screen")
def ui_btn_press():
    fr = frames_of(48, 24, 8)
    for f, c in enumerate(fr):
        w = [40, 38, 41, 43, 45, 46, 47, 47][f]; h = [16, 15, 17, 18, 20, 21, 22, 22][f]
        c.put(rrect_ring(c, 24, 12, w, h, 4, 1.2), "M", thr=0.3, lo=min(5, f // 2), hi=5)
        if f < 2:
            c.put(rrect_fill(c, 24, 12, w - 2, h - 2, 3) * .6, "M", thr=0.05, lo=0, hi=1)
    return fr


@effect("ui_btn_glow", "ui", (48, 24), 10, "버튼 강조", "테두리가 숨쉬듯 빛나고 모서리에 반짝 (반복). '여기 누르세요'.", ["gold", "holy", "heal", "pink", "electric"],
        pivot=(24, 12), hit=-1, anchor="screen", loop=True)
def ui_btn_glow():
    fr = frames_of(48, 24, 10)
    for f, c in enumerate(fr):
        p = .5 + .5 * math.sin(TAU * f / 10)
        c.put(rrect_ring(c, 24, 12, 42 + p * 2, 16 + p * 2, 4, 1.0 + p), "M", thr=0.25, lo=0 if p > .6 else 1, hi=3)
        c.put(rrect_ring(c, 24, 12, 46, 20, 5, .8) * p, "M", thr=0.35, lo=3, hi=4)
        if f in (2, 7):
            c.sparkle(4 if f == 2 else 44, 4 if f == 2 else 20, 2, "M", 0)
    return fr


@effect("ui_shine", "ui", (48, 24), 16, "반짝 훑기", "버튼·카드 위를 대각선 빛줄기가 훑고 지나감 (반복). 사각형 안쪽만 칠함.", ["holy", "gold", "steel"],
        pivot=(24, 12), hit=-1, anchor="screen", loop=True)
def ui_shine():
    fr = frames_of(48, 24, 16)
    for f, c in enumerate(fr):
        m = rrect_sd(c, 24, 12, 44, 18, 4) < 0
        sh = f * 7 - 20
        band = c.X + (24 - c.Y) * .6 - sh
        c.put(np.where(m & (band >= 0) & (band < 3), 1.0, 0), "M", thr=0.5, lo=0, hi=0)
        c.put(np.where(m & (band >= 4) & (band < 5), 1.0, 0), "M", thr=0.5, lo=1, hi=1)
    return fr


@effect("ui_badge", "ui", (16, 16), 12, "알림 배지", "빨간 점이 퐁 나타나 파동을 냄 (반복). 새 소식·미확인.", ["blood", "gold", "heal"], pivot=(8, 8), hit=-1, anchor="screen", loop=True)
def ui_badge():
    fr = frames_of(16, 16, 12)
    for f, c in enumerate(fr):
        sc = 1 if f not in (0, 1) else 1.25
        c.put(c.disc(8, 8, 3.6 * sc), "M", thr=0.02, lo=2, hi=3)
        c.put(c.ring(8, 8, 3.6 * sc, .9), "M", thr=0.3, lo=5, hi=5)
        c.dot(7, 6, "M", 0)
        if f < 6:
            c.put(c.ring(8, 8, 4 + f * .8, .8), "M", thr=0.35, lo=2 + f // 2, hi=5)
    return fr


@effect("ui_exclaim", "ui", (16, 24), 10, "퀘스트 !", "머리 위에 통통 뜨는 느낌표 (반복). 퀘스트 있음·주의.", ["gold", "blood", "heal", "mana"], pivot=(8, 20), hit=-1, anchor="head", loop=True)
def ui_exclaim():
    fr = frames_of(16, 24, 8)
    for f, c in enumerate(fr):
        y = 12 + round(1.6 * math.sin(TAU * f / 8))
        c.icon("exclaim", 8, y, scale=2)
        if f in (1, 5):
            c.sparkle(13 if f == 1 else 3, y - 4, 1, "M", 0)
    return fr


@effect("ui_question", "ui", (16, 24), 10, "퀘스트 ?", "머리 위에 통통 뜨는 물음표 (반복). 퀘스트 완료 보고·대화.", ["gold", "mana", "heal", "steel"], pivot=(8, 20), hit=-1, anchor="head", loop=True)
def ui_question():
    fr = frames_of(16, 24, 8)
    for f, c in enumerate(fr):
        y = 12 + round(1.6 * math.sin(TAU * f / 8))
        c.icon("question", 8, y, scale=2)
        if f in (1, 5):
            c.sparkle(13 if f == 1 else 3, y - 4, 1, "M", 0)
    return fr


@effect("ui_check", "ui", (32, 32), 18, "완료 체크", "체크 표시가 쾅 찍히고 링이 퍼짐. 퀘스트·미션 완료.", ["heal", "gold", "mana"], pivot=(16, 16), hit=1, anchor="screen")
def ui_check():
    fr = frames_of(32, 32, 12)
    for f, c in enumerate(fr):
        c.icon("check", 16, 16, scale=3 if f == 0 else 2, dim=max(0, f - 10))
        if 1 <= f <= 4:
            c.put(c.ring(16, 16, 9 + f * 2.5, 1.4), "M", thr=0.3, lo=f, hi=5)
        if f in (3, 7):
            c.sparkle(25, 7, 2, "M", 0)
    return fr


@effect("ui_fail_x", "ui", (32, 32), 18, "실패 X", "X 표시가 덜덜 떨리며 나타남. 실패·불가·오답.", ["blood", "smoke", "dark"], pivot=(16, 16), hit=0, anchor="screen")
def ui_fail_x():
    fr = frames_of(32, 32, 12)
    for f, c in enumerate(fr):
        jx = [0, -2, 2, -2, 2, -1, 1, 0, 0, 0, 0, 0][f]
        c.icon("xmark", 16 + jx, 16, scale=2, dim=max(0, f - 9))
    return fr


@effect("ui_pointer", "ui", (32, 40), 10, "탭 유도", "손가락이 콕콕 누르고 링이 퍼짐 (반복). 튜토리얼 안내. 기준점 = 누를 곳.", ["holy", "gold", "steel"], pivot=(10, 10), hit=-1, anchor="screen", loop=True)
def ui_pointer():
    fr = frames_of(32, 40, 10)
    for f, c in enumerate(fr):
        press = f in (3, 4)
        c.icon("hand", 16, 20 - (2 if press else 0) + (2 if f < 2 else 0), scale=2)
        if f >= 4:
            c.put(c.ring(10, 10, 2 + (f - 4) * 1.6, 1.0), "M", thr=0.3, lo=min(5, f - 4), hi=5)
    return fr


@effect("ui_loading", "ui", (24, 24), 12, "로딩", "점 8개가 빙글빙글 밝아짐 (반복).", ["holy", "gold", "mana", "steel"], pivot=(12, 12), hit=-1, anchor="screen", loop=True)
def ui_loading():
    fr = frames_of(24, 24, 8)
    for f, c in enumerate(fr):
        for i in range(8):
            a = TAU * i / 8 - math.pi / 2
            d = (f - i) % 8
            c.dot(12 + math.cos(a) * 8 - .5, 12 + math.sin(a) * 8 - .5, "M", min(5, d), 2)
    return fr


@effect("ui_gauge", "ui", (64, 16), 16, "게이지 채움", "막대가 왼쪽부터 차오르며 끝에서 불꽃, 가득 차면 번쩍. 경험치·충전 바.", ["heal", "gold", "mana", "blood", "electric"],
        pivot=(32, 8), hit=12, anchor="screen")
def ui_gauge():
    fr = frames_of(64, 16, 16)
    for f, c in enumerate(fr):
        k = min(1, ease_out(f / 11))
        c.put(rrect_ring(c, 32, 8, 58, 9, 2, 1.0), "M", thr=0.3, lo=5, hi=5)
        x1 = 5 + 54 * k
        m = (c.X >= 5) & (c.X <= x1) & (np.abs(c.Y - 8) <= 2.6)
        c.put(np.where(m, np.where(c.Y < 7, 1.0, .6), 0), "M", thr=0.1, lo=1, hi=3)
        if f < 12:
            c.sparkle(x1, 8, 1 + f % 2, "M", 0)
        if f == 12:
            c.put(rrect_fill(c, 32, 8, 60, 11, 3), "M", thr=0.02, lo=0, hi=1)
        if f in (13, 14):
            c.put(rrect_ring(c, 32, 8, 60 + (f - 12) * 2, 11 + (f - 12) * 2, 3, 1), "M", thr=0.3, lo=f - 12, hi=5)
    return fr


@effect("ui_timer_warn", "ui", (32, 32), 12, "시간 경고", "모래시계가 덜덜 떨리고 빨간 파동 (반복). 시간 얼마 안 남음.", ["blood", "gold", "fire"], pivot=(16, 16), hit=-1, anchor="screen", loop=True)
def ui_timer_warn():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        jx = [0, -1, 1, -1, 0, 0, 0, 0][f]
        c.put(c.ring(16, 16, 7 + f * 1.2, 1.1), "M", thr=0.3, lo=1 + f // 2, hi=5)
        c.icon("hourglass", 16 + jx, 16, scale=2)
    return fr


@effect("ui_countdown", "ui", (48, 48), 10, "카운트다운 3·2·1", "3, 2, 1 숫자가 하나씩 쾅 나타남 (1초 간격, 10fps × 30프레임).", ["gold", "holy", "blood", "heal"],
        pivot=(24, 24), hit=-1, anchor="screen")
def ui_countdown():
    fr = frames_of(48, 48, 30)
    for f, c in enumerate(fr):
        i, t = divmod(f, 10)
        word = "321"[i]
        draw_text(c, word, 24, 24, s=4 if t == 0 else 3, d=max(0, t - 7))
        if t < 3:
            c.put(c.ring(24, 24, 14 + t * 5, 1.4), "M", thr=0.3, lo=t + 1, hi=5)
    return fr


@effect("ui_popup", "ui", (64, 48), 22, "팝업 열림", "창 테두리가 작게 시작해 튕기듯 커지고 모서리 반짝. 팝업·보상창 열림 (창 위에 겹치기).",
        ["holy", "gold", "arcane", "steel"], pivot=(32, 24), hit=3, anchor="screen")
def ui_popup():
    fr = frames_of(64, 48, 10)
    ws = [(16, 12), (40, 30), (64, 48), (58, 44), (61, 46), (60, 45), (60, 45), (60, 45), (60, 45), (60, 45)]
    for f, c in enumerate(fr):
        w, h = ws[f]
        w = min(62, w); h = min(46, h)
        c.put(rrect_ring(c, 32, 24, w, h, 5, 1.3), "M", thr=0.3, lo=0 if f < 3 else min(5, f - 2), hi=5)
        if f == 3:
            for (x, y) in ((4, 4), (60, 4), (4, 44), (60, 44)):
                c.sparkle(x, y, 2, "M", 0)
    return fr


@effect("ui_new_tag", "ui", (32, 16), 10, "NEW 표시", "작은 NEW 글자가 통통 뛰며 반짝 (반복).", ["blood", "gold", "heal", "pink"], pivot=(16, 8), hit=-1, anchor="screen", loop=True)
def ui_new_tag():
    fr = frames_of(32, 16, 10)
    for f, c in enumerate(fr):
        y = 8 - (1 if f in (1, 2) else 0)
        draw_text(c, "NEW", 16, y, s=1, shine=(f * 5 - 8) if f >= 3 else None, ramp=(1, 2, 3))
    return fr


@effect("ui_lock_deny", "ui", (24, 24), 20, "잠김 (거절)", "자물쇠가 좌우로 덜컹 — 아직 못 엶.", ["steel", "gold", "blood"], pivot=(12, 12), hit=0, anchor="screen")
def ui_lock_deny():
    fr = frames_of(24, 24, 10)
    for f, c in enumerate(fr):
        jx = [0, -2, 2, -2, 2, -1, 1, 0, 0, 0][f]
        c.icon("lock", 12 + jx, 12, scale=2)
    return fr


def _txt(name, word, ko, desc, variants, mode="pop", s=2, n=16, H=None, banner=False, ramp=(1, 2, 3), fps=16, fade=3, loop=False, hit=0):
    W = min(128, len(word) * 7 * s + 16 + (8 if banner else 0))
    W += W % 2
    H = H or (7 * s + 18)

    @effect(name, "ui", (W, H), fps, ko, desc, variants, pivot=(W // 2, H // 2), hit=hit, anchor="screen", loop=loop)
    def _fn():
        return text_pop(W, H, n, word, mode=mode, s=s, ramp=ramp, banner=banner, fade=fade if not loop else 0, seed=len(name) * 7)
    return _fn


_txt("txt_perfect", "PERFECT", "PERFECT", "PERFECT! 글자가 크게 튀어나왔다 자리잡고 반짝. 리듬·타이밍 판정.", ["gold", "holy", "pink", "heal"])
_txt("txt_great", "GREAT", "GREAT", "GREAT 판정 글자 팝.", ["heal", "gold", "mana", "pink"])
_txt("txt_good", "GOOD", "GOOD", "GOOD 판정 글자 팝.", ["mana", "heal", "gold", "steel"])
_txt("txt_miss", "MISS", "MISS", "MISS 글자가 덜덜 떨리다 가라앉음. 빗나감·실패 판정.", ["smoke", "blood", "steel"], mode="shake", fade=4)
_txt("txt_combo", "COMBO", "COMBO", "COMBO 글자가 옆에서 슝 들어와 반짝. 연속 성공.", ["fire", "gold", "arcane", "electric"], mode="slide")
_txt("txt_win", "WIN", "WIN", "WIN 글자가 위에서 떨어져 통 튀고 띠 배경. 승리.", ["gold", "heal", "holy"], mode="drop", s=3, banner=True, n=18)
_txt("txt_lose", "LOSE", "LOSE", "LOSE 글자가 떨리며 가라앉음. 패배.", ["smoke", "blood", "dark"], mode="shake", n=18, fade=5)
_txt("txt_clear", "CLEAR", "CLEAR", "CLEAR 글자 낙하 + 띠 배경. 스테이지 클리어.", ["gold", "heal", "mana", "holy"], mode="drop", banner=True, n=18)
_txt("txt_levelup", "LEVEL UP", "LEVEL UP", "LEVEL UP 글자가 한 글자씩 타닥 나타나고 반짝.", ["gold", "heal", "arcane", "holy"], mode="type", n=18)
_txt("txt_ready", "READY", "READY", "READY 글자가 옆에서 들어옴. 시작 전 (다음에 GO!).", ["mana", "gold", "steel"], mode="slide", fade=2)
_txt("txt_go", "GO!", "GO!", "GO! 글자가 크게 쾅. 시작.", ["heal", "gold", "fire"], s=3, n=14)
_txt("txt_fight", "FIGHT!", "FIGHT!", "FIGHT! 글자 쾅. 대전 시작.", ["fire", "blood", "gold"], n=14)
_txt("txt_ko", "K.O.", "K.O.", "K.O. 글자가 크게 쾅 + 집중선. 쓰러뜨림.", ["blood", "gold", "fire"], s=3, n=16)
_txt("txt_max", "MAX", "MAX", "MAX 글자 팝. 최대치·만렙·풀강.", ["gold", "blood", "arcane"], n=14)
_txt("txt_bonus", "BONUS", "BONUS", "BONUS 글자 팝. 추가 보상.", ["gold", "pink", "heal"], n=14)
_txt("txt_fever", "FEVER", "FEVER", "FEVER 글자가 옆에서 슝. 피버 타임 시작.", ["fire", "pink", "arcane", "gold"], mode="slide")
_txt("txt_warning", "WARNING", "WARNING (반복)", "WARNING 띠가 깜빡이며 반복. 보스 등장 경고.", ["blood", "fire", "gold"], banner=True, n=8, loop=True, hit=-1, fps=8)


@effect("txt_vs", "ui", (64, 48), 16, "VS", "VS 글자가 커지며 등장하고 번개 집중선. 대결 화면.", ["fire", "gold", "electric", "blood"], pivot=(32, 24), hit=1, anchor="screen")
def txt_vs():
    fr = frames_of(64, 48, 14)
    r = rng(731)
    for f, c in enumerate(fr):
        if f < 6:
            radial_lines(c, 32, 24, 12 + f * 2, 30 + f * 2, 14, rot=f * .2, grp="A", i0=1, i1=3, sy=.75)
        s = [1, 2, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3][f]
        draw_text(c, "VS", 32, 24, s=s, d=max(0, f - 12), shine=(f - 5) * 8 - 12 if f >= 5 else None)
        if f in (2, 3):
            for i in range(3):
                x = r.uniform(4, 60)
                pts = [(x, 0)] + [(x + r.uniform(-5, 5), 48 * k / 4) for k in range(1, 5)]
                for a, b in zip(pts, pts[1:]):
                    c.line(a[0], a[1], b[0], b[1], "A", 0, 1)
    return fr
