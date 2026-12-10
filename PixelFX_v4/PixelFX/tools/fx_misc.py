"""AoE magic, projectiles, casting, movement, rewards, death."""
import math
import numpy as np
from pxcore import Canvas, Noise, Particle, draw_streak
from registry import effect
from recipes import (TAU, rng, ease_out, frames_of, shape, burst, puff_layer, puffs, pillar, spikes, nova, rain,
                     aura_loop, tick_pop, cloud_loop, vortex_loop, magic_circle, orbit_loop, bob_loop, projectile,
                     dash_dust, _impact)
from fx_elements import paste, convex, shade_fill, flame_field, bolt_points, draw_bolt


def stamp(dst, frames, x, y, t, pivot):
    """Paste frame t of a sub-effect so that its pivot lands on (x, y)."""
    if 0 <= t < len(frames):
        paste(dst, frames[t], x - pivot[0], y - pivot[1])


# ================================================================== AOE
@effect("meteor_shower", "aoe", (128, 96), 16, "메테오 샤워", "넓은 범위에 운석이 여러 개 떨어져 폭발.", ["fire", "dark", "ice"],
        pivot=(64, 84), hit=4, anchor="area", tags=["shake"])
def meteor_shower():
    return rain(128, 96, 18, ground=84, count=6, kind="meteor", angle=.45, fall=60, fall_frames=4, impact="boom", seed=301,
                spread=100, item_size=1.4, warn=True, impact_r=6)


@effect("inferno", "aoe", (96, 56), 14, "지옥불", "넓은 바닥 전체가 불길에 휩싸였다 사그라듦.", ["fire", "dark", "ice"], pivot=(48, 44), hit=3, anchor="area")
def inferno():
    nz = Noise(302, 32, 8)
    fr = frames_of(96, 56, 16)
    for f, c in enumerate(fr):
        k = [.15, .4, .7, .9, 1, 1, 1, 1, 1, 1, .9, .75, .55, .35, .2, .08][f]
        e = np.clip(1 - np.hypot((c.X - 48) / 46, (c.Y - 44) / 12), 0, 1)
        hv = lambda X: .5 + .5 * np.sin(X * .27)
        fl = flame_field(c, 4, 92, 50, 44 * k, f, 8, nz, hvar=hv)
        tx = np.clip(1 - np.abs(c.X - 48) / 46, 0, 1) ** .5
        c.put(fl * tx * .85 + e * .25 * k, "M", thr=0.22, lo=0, hi=5)
        if f < 3:
            c.put(c.ring(48, 44, 14 + f * 14, 2.6, .28), "M", thr=0.3, lo=0, hi=3)
    return fr


@effect("thunderstorm", "aoe", (96, 96), 18, "뇌우", "범위 곳곳에 번개가 연달아 내리침.", ["electric", "holy", "dark"], pivot=(48, 86), hit=3, anchor="area")
def thunderstorm():
    return rain(96, 96, 16, ground=86, count=7, kind="bolt", angle=0, fall=30, fall_frames=2, impact="burst", seed=303,
                spread=80, impact_r=6)


@effect("arrow_rain", "aoe", (96, 64), 18, "화살비", "하늘에서 화살이 비처럼 쏟아져 꽂힘.", ["steel", "fire", "poison", "ice"], pivot=(48, 54), hit=3, anchor="area")
def arrow_rain():
    return rain(96, 64, 16, ground=54, count=14, kind="arrow", angle=.3, fall=34, fall_frames=3, impact="dust", seed=304,
                spread=80, warn=True)


@effect("icicle_rain", "aoe", (96, 64), 18, "고드름비", "고드름이 우수수 떨어져 깨짐.", ["ice", "water", "dark"], pivot=(48, 54), hit=3, anchor="area")
def icicle_rain():
    return rain(96, 64, 16, ground=54, count=10, kind="icicle", angle=.1, fall=36, fall_frames=3, impact="shatter", seed=305,
                spread=80, item_size=1.2)


@effect("holy_judgment", "aoe", (96, 96), 16, "심판", "범위에 빛기둥이 차례로 내리꽂힘.", ["holy", "gold", "electric"], pivot=(48, 86), hit=3, anchor="area")
def holy_judgment():
    sub = pillar(24, 96, 9, ground=86, width=4, height=86, rise=1, hold=3, wobble=0, taper=0, particles=4, p_kind="plus",
                 rings=1, top="flat", seed=306, flicker=False)
    fr = frames_of(96, 96, 16)
    spots = [(48, 86, 0), (24, 80, 2), (72, 82, 3), (36, 90, 5), (62, 90, 6), (14, 88, 8), (84, 86, 8)]
    for f, c in enumerate(fr):
        for (x, y, t0) in spots:
            stamp(c, sub, x, y, f - t0, (12, 86))
    return fr


@effect("poison_field", "aoe", (96, 40), 10, "독 장판", "넓게 깔린 독 웅덩이와 독 안개 (반복).", ["poison", "dark", "blood"], pivot=(48, 26), hit=-1, anchor="area", loop=True)
def poison_field():
    nz = Noise(307, 32, 32)
    r = rng(307)
    bub = [(r.uniform(14, 82), r.uniform(20, 32), r.random()) for _ in range(9)]
    fr = frames_of(96, 40, 8)
    for f, c in enumerate(fr):
        a = TAU * f / 8
        e = np.clip(1 - np.hypot((c.X - 48) / 44, (c.Y - 26) / 11), 0, 1)
        v = nz(c.X / 5 + math.cos(a), c.Y / 3 + math.sin(a))
        c.put(np.where(e > 0, .25 + e * .35 + v * .35, 0), "M", thr=0.15, lo=2, hi=5)
        for (x, y, p0) in bub:
            ph = (p0 + f / 8) % 1
            shape(c, "bubble", x, y - ph * 12, ph, "M", 1)
    return fr


@effect("black_hole", "aoe", (64, 64), 12, "블랙홀", "모든 것을 빨아들이는 검은 소용돌이 (반복).", ["dark", "arcane", "blood"], hit=-1, anchor="area", loop=True)
def black_hole():
    fr = vortex_loop(64, 64, 8, 32, 32, 30, sy=.6, arms=4, twist=.3, dark_core=True, seed=308)
    r = rng(308)
    motes = [(r.uniform(0, TAU), r.random()) for _ in range(12)]
    for f, c in enumerate(fr):
        for (a, p0) in motes:
            ph = (p0 + f / 8) % 1
            rr = 30 * (1 - ph)
            c.dot(32 + math.cos(a + ph * 2) * rr, 32 + math.sin(a + ph * 2) * rr * .6, "A", int(ph * 3))
    return fr


@effect("big_explosion", "aoe", (96, 96), 15, "대폭발", "화면을 채우는 커다란 폭발. 궁극기·보스.", ["fire", "dark", "ice", "poison"], pivot=(48, 58), hit=1, anchor="area", tags=["shake"])
def big_explosion():
    from fx_attack import _explosion
    return _explosion(96, 96, 16, 1.45, 309)


@effect("chain_explosion", "aoe", (128, 48), 18, "연쇄 폭발", "왼쪽에서 오른쪽으로 폭발이 연달아 터짐.", ["fire", "dark", "electric"], pivot=(64, 36), hit=2, anchor="area")
def chain_explosion():
    from fx_attack import _explosion
    sub = _explosion(32, 32, 10, .5, 310)
    fr = frames_of(128, 48, 18)
    for f, c in enumerate(fr):
        for i in range(6):
            stamp(c, sub, 14 + i * 20, 36 - (i % 2) * 6, f - i * 1.5 if False else f - int(i * 1.5), (16, 19))
    return fr


@effect("star_rain", "aoe", (96, 64), 16, "별비", "반짝이는 별똥별이 범위에 쏟아짐.", ["arcane", "gold", "holy"], pivot=(48, 54), hit=3, anchor="area")
def star_rain():
    return rain(96, 64, 16, ground=54, count=10, kind="star", angle=.5, fall=36, fall_frames=3, impact="burst", seed=311,
                spread=80, impact_r=3)


@effect("mega_nova", "aoe", (128, 64), 16, "대충격파", "시전자 중심으로 거대한 충격파가 퍼짐. 궁극기 마무리.", ["arcane", "fire", "ice", "holy"],
        pivot=(64, 38), hit=1, anchor="area", tags=["shake"])
def mega_nova():
    fr = nova(128, 64, 13, 64, 38, 62, .4, th=4.0, style="jagged", spikes_n=16, p_kind="star", particles=20, seed=312)
    for f, c in enumerate(fr):
        if f < 6:
            c.put(c.ring(64, 38, 6 + f * 7, 2.4, .4), "A", thr=0.3, lo=min(3, f // 2))
    return fr


@effect("warning_circle", "aoe", (96, 40), 12, "경고 원", "곧 공격이 떨어질 범위 표시: 붉은 원이 깜빡이며 차오름 (반복).", ["blood", "gold", "arcane"],
        pivot=(48, 20), hit=-1, anchor="area", loop=True)
def warning_circle():
    fr = frames_of(96, 40, 10)
    for f, c in enumerate(fr):
        k = f / 10
        c.put(c.ring(48, 20, 44, 2.8, .4), "M", thr=0.25, lo=1 if f % 5 < 2 else 3, hi=5)
        c.put(c.disc(48, 20, 44 * k, .4) * .7, "M", thr=0.3, lo=3, hi=5, dither=.15)
        c.put(c.ring(48, 20, 44 * k, 2.0, .4), "M", thr=0.3, lo=2, hi=4)
    return fr


@effect("target_mark", "aoe", (48, 24), 10, "조준 표시", "대상 발밑에서 도는 조준 표시 (반복).", ["blood", "gold", "steel"], pivot=(24, 12), hit=-1, anchor="feet", loop=True)
def target_mark():
    fr = frames_of(48, 24, 8)
    for f, c in enumerate(fr):
        th = (np.arctan2((c.Y - 12) / .42, c.X - 24) + TAU * f / 8 / 4) % (TAU / 4)
        dash = th < TAU / 4 * .6
        c.put(c.ring(24, 12, 21, 2.6, .42), "M", thr=0.25, lo=1, hi=4, mask=dash)
        s = 1 if f % 4 < 2 else 0
        for dx in (-1, 1):
            c.line(24 + dx * (12 - s), 12, 24 + dx * (7 - s), 12, "M", 1, 1)
        c.line(24, 7 + s * .5, 24, 9, "M", 1, 1); c.line(24, 15, 24, 17 - s * .5, "M", 1, 1)
    return fr


# ================================================================== PROJECTILES (loops, facing right)
def _proj(name, ko, desc, variants, head, trail, size=(32, 16), head_r=4.0, trail_len=20, n=6):
    W, H = size

    def fn():
        return projectile(W, H, n, head, trail, head_r=head_r, trail_len=trail_len, seed=hash(name) % 997)
    effect(name, "projectile", size, 14, ko, desc + " 반복 재생, 오른쪽을 보는 모양, 기준점 = 머리.", variants,
           pivot=(W - 7, H // 2), hit=-1, anchor="projectile", loop=True)(fn)


_proj("proj_arrow", "화살", "일반 화살.", ["steel", "fire", "ice", "poison"], "arrow", "line", trail_len=16)
_proj("proj_ice", "얼음 창", "뾰족한 얼음 조각 + 반짝이 꼬리.", ["ice", "water", "arcane"], "shard", "sparkle")
_proj("proj_rock", "돌덩이", "날아가는 돌 + 흙먼지 꼬리.", ["rock", "earth", "fire"], "rock", "smoke")
_proj("proj_wind", "바람 칼날", "초승달 바람 칼날.", ["wind", "steel", "dark"], "blade", "wave")
_proj("proj_dark", "저주탄", "해골 어둠 구슬 + 연기 꼬리.", ["dark", "blood", "poison"], "skull", "smoke")
_proj("proj_holy", "빛의 창", "빛나는 창 + 빛 꼬리.", ["holy", "gold", "electric"], "spear", "glow", size=(40, 16))
_proj("proj_thunder", "뇌전탄", "지지직 전기 구슬 + 번개 꼬리.", ["electric", "arcane", "holy"], "bolt", "zap")
_proj("proj_shuriken", "수리검", "빙글빙글 도는 수리검.", ["steel", "dark", "gold"], "shuriken", "none", size=(24, 16))
_proj("proj_bomb", "폭탄", "불붙은 심지의 폭탄. arc 로 포물선 던지기 추천.", ["smoke", "fire", "dark"], "bomb", "none", size=(24, 24))


# ================================================================== CAST / CHARGE
@effect("cast_charge", "cast", (48, 48), 16, "기 모으기(흡수)", "주변 빛이 가운데로 모여 구슬이 커지다 번쩍. 차지 공격 준비.", ["arcane", "fire", "electric", "holy"], hit=10)
def cast_charge():
    r = rng(401)
    motes = [(r.uniform(0, TAU), r.uniform(16, 22), r.uniform(0, 3)) for _ in range(16)]
    fr = frames_of(48, 48, 13)
    for f, c in enumerate(fr):
        for (a, d, t0) in motes:
            t = f - t0
            if 0 <= t < 7:
                k = t / 6
                rr = d * (1 - k)
                x, y = 24 + math.cos(a) * rr, 24 + math.sin(a) * rr
                c.line(x, y, x + math.cos(a) * 3 * (1 - k), y + math.sin(a) * 3 * (1 - k), "M", 1, 3)
        if f < 10:
            c.put(c.disc(24, 24, 2 + f * .5 + .4 * math.sin(f * 2)), "M", thr=0.05, lo=0, hi=3)
        if f == 10:
            c.put(c.disc(24, 24, 9), "M", thr=0.05, lo=0, hi=1)
            c.put(c.star(24, 24, 20, 20, 2), "M", thr=0.1, lo=0, hi=2)
        if f in (11, 12):
            c.put(c.ring(24, 24, 10 + (f - 10) * 5, 1.6), "M", thr=0.3, lo=1 + (f - 11) * 2, hi=5)
    return fr


@effect("cast_flash", "cast", (32, 32), 22, "시전 섬광", "손끝에서 짧게 번쩍. 스킬 발동 순간.", ["arcane", "holy", "fire", "ice"], hit=0)
def cast_flash():
    return burst(32, 32, 6, flash=4, star=13, star_w=1.6, ring=(5, 13), sparks=6, spark_kind="plus", spark_sp=(1.4, 2.2), seed=402)


@effect("channel", "cast", (32, 48), 12, "채널링", "몸 둘레로 반짝이가 나선을 그리며 올라감 (반복). 주문 유지.", ["arcane", "holy", "mana", "fire"],
        pivot=(16, 44), hit=-1, anchor="feet", loop=True)
def channel():
    fr = frames_of(32, 48, 12)
    for f, c in enumerate(fr):
        for i in range(8):
            ph = (f / 12 + i / 8) % 1
            a = TAU * ph * 2 + i
            y = 44 - ph * 40
            x = 16 + math.cos(a) * 11
            front = math.sin(a) > 0
            c.sparkle(x, y, 1 if front else 0, "M", (0 if front else 2) + int(ph * 2))
        c.put(c.ring(16, 44, 11 + .8 * math.sin(f * TAU / 12), 2.4, .35), "M", thr=0.3, lo=1, hi=4)
    return fr


@effect("charge_ring", "cast", (48, 48), 18, "차지 링", "링이 세 번 안으로 조여들고 마지막에 터짐. 모으기 공격.", ["electric", "fire", "arcane", "holy"], hit=10)
def charge_ring():
    fr = frames_of(48, 48, 14)
    for f, c in enumerate(fr):
        for t0 in (0, 3, 6):
            t = f - t0
            if 0 <= t < 4:
                rr = 22 - t * 5.5
                c.put(c.ring(24, 24, rr, 1.6), "M", thr=0.25, lo=3 - t if t < 3 else 0, hi=5)
        if f < 10:
            c.put(c.disc(24, 24, 2.5 + f * .35), "M", thr=0.05, lo=0, hi=2)
        if f == 10:
            c.put(c.disc(24, 24, 8), "M", thr=0.05, lo=0, hi=1)
        if 11 <= f:
            c.put(c.ring(24, 24, 8 + (f - 10) * 5, 2.0), "M", thr=0.3, lo=(f - 11) * 2, hi=5)
            for i in range(8):
                a = TAU * i / 8
                d = 8 + (f - 10) * 5
                c.line(24 + math.cos(a) * d, 24 + math.sin(a) * d, 24 + math.cos(a) * (d + 4), 24 + math.sin(a) * (d + 4), "M", 1 + (f - 11), 3)
    return fr


@effect("rune_orbit", "cast", (40, 48), 10, "룬 회전", "룬 문자들이 몸 둘레를 돎 (반복). 마법 강화·주문 준비.", ["arcane", "holy", "fire", "ice"],
        pivot=(20, 40), hit=-1, anchor="feet", loop=True)
def rune_orbit():
    fr = frames_of(40, 48, 8)
    runes = ["rune1", "rune2", "rune3", "rune4"]
    for f, c in enumerate(fr):
        items = []
        for i in range(4):
            a = TAU * (i / 4 + f / 8 / 4 * 1) + 0
            a = TAU * i / 4 + TAU / 4 * f / 8
            items.append((math.sin(a), 20 + math.cos(a) * 15, 26 + math.sin(a) * 5, runes[i]))
        for depth, x, y, rn in sorted(items):
            c.icon(rn, x, y, dim=0 if depth > 0 else 2)
        c.put(c.ring(20, 26, 15, 2.2, .33), "M", thr=0.4, lo=3, hi=5, under=True)
    return fr


@effect("summon", "cast", (64, 72), 14, "소환", "바닥 마법진 → 빛기둥 → 연기가 펑. 소환수 등장 자리에.", ["arcane", "holy", "dark", "fire"],
        pivot=(32, 60), hit=8, anchor="feet")
def summon():
    mc = magic_circle(64, 32, 16, 32, 16, 30, sy=.42, mode="once", sides=6, runes=10, seed=406)
    pl = pillar(32, 72, 7, ground=60, width=8, height=58, rise=1, hold=3, wobble=0, taper=0, particles=6, p_kind="plus",
                top="flat", seed=406, flicker=False)
    sm = puffs(64, 48, 8, 32, 36, count=8, spread=20, rise=.8, r0=3, r1=8, seed=406)
    fr = frames_of(64, 72, 18)
    for f, c in enumerate(fr):
        stamp(c, mc, 32, 60, min(f, 15), (32, 16))
        stamp(c, pl, 32, 60, f - 5, (16, 60))
        stamp(c, sm, 32, 56, f - 9, (32, 36))
    return fr


@effect("weapon_glint", "cast", (32, 32), 14, "무기 반짝임", "칼날을 따라 빛이 한 번 훑고 별이 반짝 (반복). 무기 강화 상태.", ["steel", "gold", "fire", "ice"],
        hit=-1, loop=True)
def weapon_glint():
    fr = frames_of(32, 32, 10)
    for f, c in enumerate(fr):
        if f < 5:
            k = f / 4
            x = 4 + k * 24; y = 28 - k * 24
            c.put(c.lens(x - 4, y + 4, x + 4, y - 4, 1.6, peak=.5), "M", thr=0.15, lo=0, hi=2)
        if f in (4, 5, 6):
            c.sparkle(27, 5, [2, 3, 1][f - 4], "M", 0)
    return fr


# ================================================================== MOVEMENT
@effect("dash_dust", "move", (64, 32), 18, "대시 먼지", "달려나갈 때 뒤로 남는 먼지 + 속도선. 오른쪽으로 달릴 때 기준(왼쪽으로 쏠림).", ["earth", "smoke", "wind"],
        pivot=(48, 28), hit=0, anchor="feet")
def dash_dust_fx():
    return dash_dust(64, 32, 10, 28, 48, -1, count=5, seed=501)


@effect("jump_dust", "move", (48, 24), 18, "점프 먼지", "뛰어오를 때 발밑에서 좌우로 퍼지는 먼지.", ["earth", "smoke", "water"], pivot=(24, 20), hit=0, anchor="feet")
def jump_dust():
    return puffs(48, 24, 9, 24, 19, count=4, spread=16, rise=.3, r0=2, r1=5, dirs=[math.pi, 0, math.pi + .3, -.3], seed=502, ring=True)


@effect("land_dust", "move", (64, 32), 18, "착지 먼지", "쿵 착지할 때 크게 퍼지는 먼지 + 돌 부스러기.", ["earth", "smoke", "rock"], pivot=(32, 26), hit=0, anchor="feet")
def land_dust():
    fr = puffs(64, 32, 10, 32, 25, count=6, spread=24, rise=.4, r0=2.5, r1=6.5, dirs=[math.pi, 0, math.pi + .2, -.2, math.pi + .45, -.45], seed=503, ring=True)
    r = rng(503)
    bits = [Particle(32 + r.uniform(-4, 4), 24, r.uniform(-2, 2), r.uniform(-2.4, -1), 6, g=.4) for _ in range(6)]
    for f, c in enumerate(fr):
        for p in bits:
            if p.alive:
                c.dot(p.x, p.y, "M", 2 + int(p.k * 3))
                p.step()
    return fr


def _teleport(reverse=False):
    fr = frames_of(32, 64, 12)
    for f, c in enumerate(fr):
        t = (11 - f) if reverse else f
        w = max(0.0, 10 - t * 2.2)
        h = 50 if t < 4 else max(0, 50 - (t - 4) * 12)
        if w > .4 and h > 0:
            hh, _ = c.seg(16, 58, 16, 58 - h, w, w * .6)
            c.put(hh, "M", thr=0.1, lo=0, hi=3)
        if t >= 3:
            for i in range(6):
                k = (t - 3) / 8
                c.sparkle(8 + i * 3.2, 56 - k * 50 - (i % 3) * 6, 1 if k < .6 else 0, "M", int(k * 3))
        if t < 4:
            c.put(c.ring(16, 58, 8 + t * 2, 2.2, .35), "M", thr=0.3, lo=t, hi=5)
    return fr


@effect("teleport_out", "move", (32, 64), 18, "순간이동 (사라짐)", "몸이 빛줄기로 좁아지며 위로 사라짐.", ["arcane", "holy", "electric", "dark"], pivot=(16, 58), hit=4, anchor="feet")
def teleport_out():
    return _teleport(False)


@effect("teleport_in", "move", (32, 64), 18, "순간이동 (나타남)", "위에서 빛줄기가 내려와 몸이 나타남.", ["arcane", "holy", "electric", "dark"], pivot=(16, 58), hit=8, anchor="feet")
def teleport_in():
    return _teleport(True)


@effect("smoke_puff", "move", (48, 48), 16, "연막 펑", "펑! 연기가 터지며 사라지거나 나타남. 닌자·변신.", ["smoke", "pink", "dark", "earth"], pivot=(24, 30), hit=0, anchor="center")
def smoke_puff():
    return puffs(48, 48, 11, 24, 28, count=8, spread=15, rise=.6, r0=3, r1=8, seed=507, flash=True)


@effect("footstep", "move", (24, 16), 14, "발걸음 먼지", "걸을 때 발밑의 작은 먼지.", ["earth", "smoke", "water"], pivot=(12, 12), hit=0, anchor="feet")
def footstep():
    return puffs(24, 16, 6, 12, 11, count=3, spread=5, rise=.3, r0=1.5, r1=3, seed=508)


@effect("speed_lines", "move", (64, 32), 20, "질주 선", "몸 뒤로 흐르는 속도선 (반복). 질주·가속 중.", ["steel", "wind", "gold"], pivot=(48, 16), hit=-1, anchor="center", loop=True)
def speed_lines():
    r = rng(509)
    lines = [(r.uniform(4, 28), r.uniform(6, 18), r.random()) for _ in range(9)]
    fr = frames_of(64, 32, 6)
    for f, c in enumerate(fr):
        for (y, L, p0) in lines:
            ph = (p0 + f / 6) % 1
            x1 = 48 - ph * 52
            c.line(x1 - L, y, x1, y, "M", 4, 1 + int(ph * 2))
    return fr


@effect("blink_flash", "move", (32, 48), 22, "점멸", "번쩍하고 짧게 사라졌다 나타나는 빛. 회피·점멸.", ["holy", "arcane", "electric"], pivot=(16, 44), hit=0, anchor="feet")
def blink_flash():
    fr = frames_of(32, 48, 7)
    for f, c in enumerate(fr):
        if f < 3:
            w = [6, 3, 1.4][f]
            h, _ = c.seg(16, 44, 16, 4, w, w)
            c.put(h, "M", thr=0.1, lo=0, hi=2)
            c.put(c.star(16, 24, 12 + f * 3, 4, 1.2), "M", thr=0.2, lo=0, hi=2)
        if 1 <= f <= 5:
            c.put(c.ring(16, 44, 4 + f * 2.4, 2.4, .35), "M", thr=0.3, lo=f - 1, hi=5)
            for i in range(4):
                a = TAU * i / 4 + .6
                d = 4 + f * 2.5
                c.dot(16 + math.cos(a) * d, 24 + math.sin(a) * d * 1.5, "M", f)
    return fr


# ================================================================== REWARD / UI
@effect("coin_spin", "reward", (16, 16), 12, "동전 회전", "빙글빙글 도는 동전 (반복).", ["gold", "steel", "fire"], hit=-1, anchor="screen", loop=True)
def coin_spin():
    fr = frames_of(16, 16, 6)
    seq = ["coin0", "coin1", "coin2", "coin3", "coin2", "coin1"]
    for f, c in enumerate(fr):
        c.icon(seq[f], 8, 8, flip=f > 3)
    return fr


@effect("coin_burst", "reward", (64, 64), 18, "동전 폭발", "동전이 튀어나와 통통 튀다 멈춤. 보상 획득.", ["gold", "steel"], pivot=(32, 52), hit=0, anchor="feet")
def coin_burst():
    r = rng(602)
    seq = ["coin0", "coin1", "coin2", "coin3", "coin2", "coin1"]
    coins = [[32, 48, r.uniform(-2.6, 2.6), r.uniform(-5, -3), int(r.integers(0, 6))] for _ in range(9)]
    fr = frames_of(64, 64, 18)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(32, 48, 7), "M", thr=0.05, lo=0, hi=2)
        if f == 1:
            c.put(c.ring(32, 48, 9, 1.6, .6), "M", thr=0.3, lo=1, hi=4)
        for co in coins:
            co[0] += co[2]; co[1] += co[3]; co[3] += .55
            if co[1] > 56:
                co[1] = 56; co[3] = -co[3] * .45; co[2] *= .6
            co[0] = min(58, max(6, co[0]))
            c.icon(seq[(co[4] + f) % 6], co[0], co[1])
        if f > 12:
            for i, co in enumerate(coins[:3]):
                if (f + i) % 4 == 0:
                    c.sparkle(co[0] + 3, co[1] - 4, 1, "M", 0)
    return fr


@effect("gem_sparkle", "reward", (16, 16), 10, "보석 반짝", "반짝 빛나는 보석 (반복).", ["arcane", "blood", "ice", "nature", "gold"], hit=-1, anchor="screen", loop=True)
def gem_sparkle():
    fr = frames_of(16, 16, 8)
    for f, c in enumerate(fr):
        c.icon("gem", 8, 9)
        if f in (2, 3, 4):
            c.sparkle(11, 5, [1, 2, 1][f - 2], "M", 0)
    return fr


@effect("star_burst", "reward", (48, 48), 18, "별 터짐", "별 아이콘이 사방으로 팡 튐. 성공·만점.", ["gold", "holy", "pink"], hit=0)
def star_burst():
    r = rng(604)
    stars = [Particle(24, 24, math.cos(a) * s, math.sin(a) * s, 9, g=.1, drag=.86) for a, s in [(TAU * i / 7 + .3, r.uniform(2.4, 3.2)) for i in range(7)]]
    fr = frames_of(48, 48, 12)
    for f, c in enumerate(fr):
        if f == 0:
            c.put(c.disc(24, 24, 7), "M", thr=0.05, lo=0, hi=2)
        if f in (1, 2):
            c.put(c.ring(24, 24, 8 + f * 4, 1.6), "M", thr=0.3, lo=f, hi=5)
        for p in stars:
            if p.alive:
                c.icon("star", p.x, p.y, dim=max(0, int(p.k * 5) - 2))
                p.step()
    return fr


@effect("level_up", "reward", (48, 80), 16, "레벨업", "빛기둥 + 올라가는 고리 + 화살표 + 반짝이.", ["gold", "holy", "heal", "arcane"], pivot=(24, 74), hit=4, anchor="feet")
def level_up():
    fr = pillar(48, 80, 18, ground=74, width=6, height=72, rise=2, hold=10, wobble=0, taper=-.3, particles=10, p_kind="plus",
                rings=3, top="flat", seed=605, flicker=False)
    for f, c in enumerate(fr):
        for i, x in enumerate((8, 40, 14, 34)):
            t = f - 3 - i * 2
            if 0 <= t < 8:
                c.icon("arrow_up", x, 66 - t * 7, dim=max(0, t - 5))
        if f == 4:
            c.put(c.disc(24, 40, 14, 2), "M", thr=0.15, lo=0, hi=2)
    return fr


@effect("chest_glow", "reward", (64, 64), 14, "상자 빛", "상자가 열릴 때 쏟아지는 빛살 + 반짝이. 기준점 = 상자 입구.", ["gold", "holy", "arcane"], pivot=(32, 44), hit=1)
def chest_glow():
    fr = frames_of(64, 64, 16)
    r = rng(606)
    sp = []
    for f, c in enumerate(fr):
        k = [.3, .7, 1, 1, 1, 1, 1, 1, 1, 1, .9, .75, .6, .4, .25, .1][f]
        th = np.arctan2(c.Y - 44, c.X - 32)
        up = (th < -.25) & (th > -math.pi + .25)
        rays = np.clip(np.cos(th * 9 + f * .3) * 1.5 - .5, 0, 1)
        rr = np.hypot(c.X - 32, c.Y - 44)
        heat = np.where(up, rays * np.clip(1 - rr / (40 * k + 1), 0, 1) * k, 0)
        c.put(heat, "M", thr=0.12, lo=0, hi=4)
        c.put(c.disc(32, 44, 9 * k, .5), "M", thr=0.05, lo=0, hi=2)
        if 1 <= f <= 10:
            for _ in range(2):
                a = r.uniform(-math.pi * .85, -math.pi * .15)
                sp.append(Particle(32, 42, math.cos(a) * r.uniform(1.4, 2.6), math.sin(a) * r.uniform(1.6, 2.8), 7, g=.12))
        for p in sp:
            if p.alive:
                shape(c, "star" if p.k < .4 else "plus", p.x, p.y, p.k, "A", 0)
                p.step()
    return fr


@effect("xp_orbs", "reward", (48, 48), 16, "경험치 구슬", "구슬이 퐁퐁 튀어나왔다가 오른쪽 위로 빨려감.", ["heal", "mana", "gold"], pivot=(24, 32), hit=-1)
def xp_orbs():
    r = rng(607)
    orbs = [(r.uniform(-1, 1), r.uniform(-1.2, -.4), int(r.integers(0, 4))) for _ in range(7)]
    fr = frames_of(48, 48, 16)
    for f, c in enumerate(fr):
        for i, (vx, vy, d) in enumerate(orbs):
            t = f - d * .5
            if t < 0:
                continue
            if t < 6:
                x = 24 + vx * 9 * ease_out(t / 6); y = 32 + vy * 10 * ease_out(t / 6) + math.sin(t + i) * .8
            else:
                k = min(1, (t - 6) / 5)
                x0 = 24 + vx * 9; y0 = 32 + vy * 10
                x = x0 + (46 - x0) * k * k; y = y0 + (2 - y0) * k * k
                if k >= 1:
                    continue
            c.icon("orb", x, y)
    return fr


@effect("heart_pickup", "reward", (32, 32), 16, "하트 획득", "하트가 퐁 튀며 반짝이고 위로 떠오름. 체력 아이템.", ["pink", "blood", "heal"], hit=0)
def heart_pickup():
    fr = frames_of(32, 32, 12)
    for f, c in enumerate(fr):
        y = 20 - ease_out(f / 11) * 12
        sc = 2 if f in (1, 2) else 1
        if f < 11:
            c.icon("heart", 16, y, dim=max(0, f - 8), scale=sc)
        if f in (2, 4, 6):
            c.sparkle(16 + (7 if f != 4 else -7), y - 4, 1, "M", 0)
        if f < 3:
            c.put(c.ring(16, 20, 5 + f * 3, 1.4), "M", thr=0.3, lo=1 + f, hi=5)
    return fr


@effect("sparkle", "reward", (32, 32), 10, "반짝이", "여기저기 반짝반짝 (반복). 아이템·희귀도 강조.", ["gold", "holy", "arcane", "ice"], hit=-1, anchor="screen", loop=True)
def sparkle():
    r = rng(609)
    pts = [(r.uniform(4, 28), r.uniform(4, 28), int(r.integers(0, 10))) for _ in range(6)]
    fr = frames_of(32, 32, 10)
    for f, c in enumerate(fr):
        for (x, y, t0) in pts:
            a = (f - t0) % 10
            if a < 4:
                c.sparkle(x, y, [1, 2, 3, 1][a], "M", [1, 0, 0, 2][a])
    return fr


@effect("tap_ring", "reward", (32, 32), 22, "탭", "터치한 자리에 퐁 퍼지는 링. UI 피드백.", ["holy", "gold", "steel", "pink"], hit=0, anchor="screen")
def tap_ring():
    fr = frames_of(32, 32, 7)
    for f, c in enumerate(fr):
        c.put(c.ring(16, 16, 3 + f * 2.2, max(1, 2 - f * .2)), "M", thr=0.25, lo=min(5, f // 2), hi=5)
        if 1 <= f <= 4:
            for i in range(6):
                a = TAU * i / 6
                d = 6 + f * 2
                c.line(16 + math.cos(a) * d, 16 + math.sin(a) * d, 16 + math.cos(a) * (d + 2), 16 + math.sin(a) * (d + 2), "M", f, 3)
        if f == 0:
            c.put(c.disc(16, 16, 3), "M", thr=0.05, lo=0, hi=1)
    return fr


@effect("confetti", "reward", (96, 96), 16, "꽃가루", "위에서 색종이가 팔랑팔랑 쏟아짐. 승리·축하.", ["gold", "pink", "heal", "arcane"], hit=-1, anchor="screen")
def confetti():
    r = rng(611)
    bits = [(r.uniform(4, 92), r.uniform(-90, 30), r.uniform(1.4, 2.4), r.uniform(0, TAU), int(r.integers(0, 2))) for _ in range(60)]
    fr = frames_of(96, 96, 24)
    for f, c in enumerate(fr):
        for (x, y0, vy, w, g) in bits:
            y = y0 + f * vy * 2.2
            if -4 < y < 98:
                xx = x + math.sin(w + f * .5) * 4
                flip = math.cos(w + f * .7)
                grp = "A" if g else "M"
                idx = 1 if flip > 0 else 2
                if abs(flip) > .3:
                    c.dot(xx, y, grp, idx, 2); c.dot(xx + 2, y, grp, idx + 1); c.dot(xx + 2, y + 1, grp, idx + 1)
                else:
                    c.dot(xx, y, grp, idx + 1); c.dot(xx + 1, y, grp, idx + 1); c.dot(xx + 2, y, grp, idx + 1)
    return fr


@effect("item_glow", "reward", (32, 32), 10, "아이템 후광", "아이템 뒤에서 도는 빛살 (반복). 희귀 아이템 표시.", ["gold", "arcane", "holy", "blood"], hit=-1, anchor="screen", loop=True)
def item_glow():
    fr = frames_of(32, 32, 8)
    for f, c in enumerate(fr):
        th = np.arctan2(c.Y - 16, c.X - 16) + TAU / 6 * f / 8
        rays = np.clip(np.cos(th * 6) * 1.4 - .4, 0, 1)
        rr = np.hypot(c.X - 16, c.Y - 16)
        c.put(rays * np.clip(1 - rr / 15, 0, 1), "M", thr=0.15, lo=1, hi=5)
        c.put(c.disc(16, 16, 6), "M", thr=0.2, lo=2, hi=4, under=True)
    return fr


@effect("unlock", "reward", (48, 48), 16, "해금", "자물쇠가 덜컹거리다 펑 열리며 반짝. 새 스킬·스테이지 해금.", ["gold", "arcane", "holy"], hit=6, anchor="screen")
def unlock():
    fr = burst(48, 48, 14, flash=6, star=22, star_w=2.2, ring=(8, 20), ring_grp="A", sparks=10, spark_kind="plus", sparkles=6, seed=613)
    out = frames_of(48, 48, 14)
    for f, c in enumerate(out):
        if f < 6:
            jx = [0, -1, 1, -1, 1, 0][f]
            c.icon("lock", 24 + jx, 24, scale=2)
        else:
            paste(c, fr[f - 6], 0, 0)
            if f < 9:
                c.icon("lock", 24, 24 - (f - 6) * 3, scale=2, dim=f - 6)
    return out


# ================================================================== DEATH
@effect("death_poof", "death", (48, 48), 16, "퇴장 연기", "적이 쓰러질 때 펑 연기 + 별. 기본 사망 연출.", ["smoke", "pink", "dark"], pivot=(24, 36), hit=0, anchor="feet")
def death_poof():
    fr = puffs(48, 48, 11, 24, 30, count=8, spread=14, rise=.8, r0=3, r1=8, seed=701, flash=True)
    for f, c in enumerate(fr):
        if 1 <= f <= 5:
            for i in range(4):
                a = TAU * i / 4 + .4
                d = 8 + f * 3
                c.sparkle(24 + math.cos(a) * d, 28 + math.sin(a) * d * .8, 1, "A", min(3, f // 2))
    return fr


@effect("soul_rise", "death", (32, 64), 12, "영혼 상승", "작은 유령이 흔들리며 위로 올라가 사라짐.", ["holy", "mana", "dark"], pivot=(16, 58), hit=-1, anchor="feet")
def soul_rise():
    fr = frames_of(32, 64, 16)
    for f, c in enumerate(fr):
        y = 50 - f * 3
        x = 16 + math.sin(f * .8) * 3
        c.icon("ghost", x, y, dim=min(1, max(0, f - 12)), scale=2)
        if f < 12 and f % 2 == 0:
            c.dot(x - 2, y + 7, "M", 3); c.dot(x + 2, y + 9, "M", 4)
    return fr


@effect("disintegrate", "death", (48, 48), 16, "분해", "몸이 픽셀 가루가 되어 오른쪽 위로 흩날림.", ["dark", "holy", "fire", "ice"], pivot=(16, 44), hit=-1, anchor="feet")
def disintegrate():
    r = rng(703)
    pts = [(r.uniform(6, 26), r.uniform(8, 44)) for _ in range(70)]
    fr = frames_of(48, 48, 16)
    for f, c in enumerate(fr):
        for i, (x, y) in enumerate(pts):
            start = (44 - y) / 40 * 8 + (i % 5) * .3
            t = f - start
            if t < 0:
                c.dot(x, y, "M", 3)
            elif t < 8:
                c.dot(x + t * (1.2 + (i % 3) * .5), y - t * (.6 + (i % 4) * .3), "M", min(5, 1 + int(t * .6)))
    return fr


@effect("grave", "death", (32, 32), 14, "묘비", "쓰러진 자리에 작은 묘비가 퐁 솟음 (귀여운 사망 표시).", ["rock", "smoke", "earth"], pivot=(16, 28), hit=-1, anchor="feet")
def grave():
    fr = frames_of(32, 32, 12)
    for f, c in enumerate(fr):
        y = [34, 26, 20, 18, 19, 20, 20, 20, 20, 20, 20, 20][f]
        c.icon("tomb", 16, y, scale=1)
        c.put(c.disc(16, 28, 9, .3), "S", thr=0.3, lo=2, under=True)
        if 1 <= f <= 5:
            puff_layer(c, [(16 + s * (6 + f * 1.5), 27 - f * .5, 2 + f * .4) for s in (-1, 1)], "S", dissolve=f * .12, seed=f)
    return fr


@effect("ko_burst", "death", (48, 32), 18, "KO", "머리 위로 별과 X 눈 표시가 팡. 기절·KO.", ["gold", "blood", "steel"], pivot=(24, 20), hit=0, anchor="head")
def ko_burst():
    fr = frames_of(48, 32, 12)
    for f, c in enumerate(fr):
        k = ease_out((f + 1) / 4)
        for i in range(5):
            a = -math.pi + math.pi * (i + .5) / 5
            c.icon("star", 24 + math.cos(a) * 18 * k, 22 + math.sin(a) * 14 * k, dim=max(0, f - 8))
        if f < 9:
            for s in (-1, 1):
                x = 24 + s * 5
                c.line(x - 2, 18, x + 2, 22, "M", 1, 1); c.line(x - 2, 22, x + 2, 18, "M", 1, 1)
    return fr


@effect("dark_dissolve", "death", (32, 48), 14, "어둠 소멸", "검은 기운에 휩싸여 땅속으로 가라앉듯 사라짐. 언데드·악마.", ["dark", "blood", "poison"], pivot=(16, 44), hit=-1, anchor="feet")
def dark_dissolve():
    nz = Noise(706)
    fr = frames_of(32, 48, 14)
    for f, c in enumerate(fr):
        top = 6 + f * 3.0
        body = np.clip(1 - np.hypot((c.X - 16) / 10, (c.Y - 26) / 19), 0, 1)
        v = nz(c.X / 2.5, c.Y / 2.5 + f * .7)
        heat = np.where((c.Y > top) & (body > 0), .35 + body * .4 + v * .3, 0)
        heat = np.where(v < (f / 14) * .55, 0, heat)
        c.put(heat, "M", thr=0.25, lo=3, hi=5)
        edge = (np.abs(c.Y - top) < 1.2) & (body > .05)
        c.code[edge] = 41
        for i in range(5):
            ph = (f / 14 + i / 5) % 1
            c.dot(5 + i * 5.5, top - ph * 10, "A", 1 + int(ph * 2))
        c.put(c.disc(16, 45, 12 - f * .4, .3), "M", thr=0.3, lo=4, hi=5)
    return fr
