"""v150: 룬 아이콘 10종(stones.png 24~33칸)을 '룬이 새겨진 돌멩이'로 통일해 직접 그린다.

예전 v114의 DCSS 룬 타일은 두루마리·뼈·석판처럼 모양이 제각각이었고, 2단계 잉걸이 너무 화려했다.
이제 모두 같은 양식(돌 + 새긴 룬 문자)이고, 등급이 오를수록
  - 돌이 매끈하고 대칭에 가까워지고(낮은 등급은 울퉁불퉁·얼룩),
  - 새긴 글자의 빛이 밝고 넓어지고,
  - 7단계부터 결정·테두리·후광·반짝임이 붙는다.
32px로 그린 뒤 최근접 2배 확대해 64px 칸에 넣는다. 자체 제작(제한 없음).
실행: demo 폴더에서 python tools/generate_runes.py
"""
from __future__ import annotations

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, '..', 'assets', 'ui', 'stones.png')
INK = (18, 14, 16, 255)

# 재 잉걸 서약 새벽 무덤 서리 핏빛 심연 성소 잔광
# stone: 4 shades light→dark, glyph color, glow strength 0..1, radius, roughness, extras
RUNES = [
    dict(k='ash', stone=[(150, 146, 140), (118, 114, 110), (88, 85, 82), (60, 58, 56)], glyph=(196, 190, 178), glow=0.0, r=10.0, rough=.20, n=7, spots=10),
    dict(k='ember', stone=[(112, 96, 88), (86, 72, 66), (64, 52, 48), (44, 36, 34)], glyph=(232, 128, 60), glow=.18, r=10.2, rough=.18, n=7, spots=8, cracks=(200, 90, 40)),
    dict(k='oath', stone=[(206, 178, 128), (170, 142, 96), (134, 108, 70), (98, 76, 50)], glyph=(250, 214, 110), glow=.25, r=10.4, rough=.15, n=8, spots=6),
    dict(k='dawn', stone=[(226, 214, 186), (196, 182, 152), (160, 146, 118), (120, 108, 86)], glyph=(255, 236, 150), glow=.35, r=10.6, rough=.12, n=9, spots=4),
    dict(k='grave', stone=[(150, 162, 150), (118, 130, 120), (88, 100, 92), (60, 70, 64)], glyph=(196, 240, 200), glow=.42, r=10.8, rough=.11, n=9, spots=3, moss=True),
    dict(k='frost', stone=[(186, 206, 222), (146, 170, 192), (106, 130, 158), (72, 92, 122)], glyph=(170, 236, 255), glow=.5, r=11.0, rough=.08, n=10, spots=2, frost=True),
    dict(k='blood', stone=[(170, 70, 76), (132, 46, 54), (98, 30, 40), (66, 18, 28)], glyph=(255, 120, 120), glow=.62, r=11.2, rough=.06, n=12, spots=0, shards=(255, 90, 100)),
    dict(k='abyss', stone=[(112, 82, 150), (82, 58, 118), (58, 40, 88), (36, 24, 60)], glyph=(214, 150, 255), glow=.74, r=11.4, rough=.04, n=14, spots=0, aura=(190, 110, 255)),
    dict(k='sanct', stone=[(250, 246, 236), (226, 220, 206), (190, 184, 168), (150, 144, 130)], glyph=(255, 214, 120), glow=.85, r=11.6, rough=.025, n=16, spots=0, rim=(232, 188, 92), aura=(255, 236, 170)),
    dict(k='relic', stone=[(255, 226, 150), (236, 188, 92), (196, 144, 58), (150, 102, 36)], glyph=(255, 255, 228), glow=1.0, r=11.8, rough=.0, n=24, spots=0, rim=(255, 246, 200), aura=(255, 210, 110), sparkle=True),
]

# Rune letters (Elder Futhark-like), strokes in a 0..1 box.
GLYPHS = [
    [[(.3, 0), (.3, 1)], [(.3, .15), (.75, .35)], [(.3, .45), (.75, .65)]],          # ᚨ-ish (ash)
    [[(.3, 0), (.3, 1)], [(.3, .1), (.75, .45)], [(.75, .45), (.75, 1)]],            # ᚢ
    [[(.35, 0), (.35, 1)], [(.35, .25), (.75, .5)], [(.75, .5), (.35, .75)]],        # ᚦ
    [[(.5, 0), (.5, 1)], [(.5, .3), (.15, .05)], [(.5, .3), (.85, .05)]],            # ᛉ
    [[(.3, 0), (.3, 1)], [(.3, 0), (.75, .25)], [(.75, .25), (.3, .5)], [(.3, .5), (.75, 1)]],  # ᚱ
    [[(.5, 0), (.5, 1)], [(.2, .25), (.8, .75)], [(.8, .25), (.2, .75)]],            # ᛟ-ish star
    [[(.2, 0), (.8, 1)], [(.8, 0), (.2, 1)]],                                       # ᚷ
    [[(.3, 0), (.3, 1)], [(.7, 0), (.7, 1)], [(.3, .35), (.7, .65)]],               # ᚺ
    [[(.5, 0), (.5, 1)], [(.5, .5), (.15, .2)], [(.5, .5), (.85, .2)], [(.5, .5), (.15, .8)], [(.5, .5), (.85, .8)]],  # ᛝ-ish
    [[(.5, 0), (.15, .5)], [(.15, .5), (.5, 1)], [(.5, 1), (.85, .5)], [(.85, .5), (.5, 0)], [(.5, .2), (.5, .8)]],   # diamond ᛜ
]


def stone_shape(rd: dict, rng: random.Random):
    """Irregular pebble outline: fewer, noisier points for low tiers."""
    n, R, rough = rd['n'], rd['r'], rd['rough']
    cx, cy = 16, 15
    pts = []
    for i in range(n):
        a = i / n * math.tau + rng.uniform(-.15, .15) * rough * 4
        rr = R * (1 + rng.uniform(-rough, rough))
        pts.append((cx + math.cos(a) * rr * 1.04, cy + math.sin(a) * rr * .9))
    return pts


def draw_rune(t: int) -> Image.Image:
    rd = RUNES[t]
    rng = random.Random(1000 + t * 77)
    S = 32
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # drop shadow
    d.ellipse((7, 24, 26, 29), fill=(0, 0, 0, 90))
    # aura behind the stone for the top tiers
    if rd.get('aura'):
        au = Image.new('RGBA', (S * 4, S * 4), (0, 0, 0, 0))
        ad = ImageDraw.Draw(au)
        a = int(70 + 70 * rd['glow'])
        ad.ellipse((S * 4 * .12, S * 4 * .1, S * 4 * .88, S * 4 * .86), fill=rd['aura'] + (a,))
        au = au.filter(ImageFilter.GaussianBlur(10)).resize((S, S), Image.LANCZOS)
        im.alpha_composite(au)
    pts = stone_shape(rd, rng)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    px = im.load()
    mk = mask.load()
    sh = rd['stone']
    # dome lighting, light from top-left; low tiers get blotchy texture
    for y in range(S):
        for x in range(S):
            if not mk[x, y]:
                continue
            nx, ny = (x - 16) / rd['r'], (y - 15) / rd['r']
            dd = min(1, nx * nx + ny * ny)
            nz = math.sqrt(1 - dd)
            lit = (-nx * .55 - ny * .65 + nz * .6)
            lit += rng.uniform(-.25, .25) * rd['rough'] * 3
            idx = 0 if lit > .72 else 1 if lit > .35 else 2 if lit > .0 else 3
            px[x, y] = sh[idx] + (255,)
    # rough-stone specks / chips
    for _ in range(rd.get('spots', 0)):
        x, y = rng.randint(8, 24), rng.randint(7, 23)
        if mk[x, y]:
            px[x, y] = sh[3] + (255,) if rng.random() < .6 else sh[0] + (255,)
    if rd.get('moss'):
        for _ in range(9):
            x, y = rng.randint(7, 25), rng.randint(15, 24)
            if mk[x, y]:
                px[x, y] = (96, 132, 70, 255) if rng.random() < .6 else (130, 170, 90, 255)
    # outline
    d.polygon(pts, outline=INK)
    if rd.get('rim'):
        # polished inlay band just inside the edge
        inner = [(16 + (x - 16) * .82, 15 + (y - 15) * .82) for x, y in pts]
        d.polygon(inner, outline=rd['rim'] + (255,))
    if rd.get('frost'):
        for x, y in pts[:len(pts) // 2 + 1]:
            qx, qy = round(16 + (x - 16) * .9), round(15 + (y - 15) * .9)
            if y < 15 and mk[qx, qy]:
                d.point((qx, qy), fill=(240, 252, 255, 255))
    # glyph: carved groove + lit line + glow
    G = GLYPHS[t]
    box = (11, 8, 21, 21)
    to = lambda p: (box[0] + p[0] * (box[2] - box[0]), box[1] + p[1] * (box[3] - box[1]))
    if rd['glow'] > 0:
        gl = Image.new('RGBA', (S * 4, S * 4), (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        for seg in G:
            a, b = to(seg[0]), to(seg[1])
            gd.line([(a[0] * 4, a[1] * 4), (b[0] * 4, b[1] * 4)], fill=rd['glyph'] + (int(255 * rd['glow']),), width=int(6 + 10 * rd['glow']))
        gl = gl.filter(ImageFilter.GaussianBlur(4 + 6 * rd['glow'])).resize((S, S), Image.LANCZOS)
        # keep the glow mostly on the stone
        gm = Image.new('L', (S, S), 0)
        ImageDraw.Draw(gm).polygon(pts, fill=int(150 + 105 * rd['glow']))
        if rd['glow'] >= .7:
            gm = Image.new('L', (S, S), 255)
        im.alpha_composite(Image.composite(gl, Image.new('RGBA', (S, S), (0, 0, 0, 0)), gm))
    for seg in G:
        a, b = to(seg[0]), to(seg[1])
        d.line([(a[0] + .6, a[1] + .8), (b[0] + .6, b[1] + .8)], fill=sh[3] + (255,), width=1)   # groove shadow
    lit_col = rd['glyph'] if rd['glow'] > 0 else tuple(int(c * .55) for c in sh[3])
    for seg in G:
        d.line([to(seg[0]), to(seg[1])], fill=lit_col + (255,), width=1)
    if rd['glow'] >= .5:
        # bright core pixels
        for seg in G:
            a, b = to(seg[0]), to(seg[1])
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            d.point((round(m[0]), round(m[1])), fill=(255, 255, 255, 255))
    if rd.get('cracks'):
        # a couple of faint ember cracks (kept small: 2nd tier only)
        c = rd['cracks'] + (200,)
        d.line([(9, 18), (11, 20), (10, 22)], fill=c)
        d.line([(22, 11), (23, 13)], fill=c)
    if rd.get('shards'):
        for x, y, h in ((9, 9, 4), (23, 10, 3)):
            d.polygon([(x - 1, y + 2), (x, y - h + 2), (x + 1, y + 2)], fill=rd['shards'] + (255,), outline=INK)
    # specular highlight: bigger/brighter on polished high tiers
    hl = sh[0]
    if t >= 3:
        d.point((11, 9), fill=tuple(min(255, c + 40) for c in hl) + (255,))
    if t >= 6:
        d.line([(10, 10), (12, 8)], fill=(255, 255, 255, 230))
    if rd.get('sparkle'):
        for x, y in ((6, 6), (26, 8), (25, 22)):
            d.point((x, y), fill=(255, 255, 255, 255))
            d.point((x - 1, y), fill=(255, 240, 180, 200)); d.point((x + 1, y), fill=(255, 240, 180, 200))
            d.point((x, y - 1), fill=(255, 240, 180, 200)); d.point((x, y + 1), fill=(255, 240, 180, 200))
    return im


def main():
    sheet = Image.open(SHEET).convert('RGBA')
    for t in range(len(RUNES)):
        i = 24 + t
        x, y = (i % 8) * 64, (i // 8) * 64
        sheet.paste((0, 0, 0, 0), (x, y, x + 64, y + 64))
        sheet.alpha_composite(draw_rune(t).resize((64, 64), Image.NEAREST), (x, y))
    sheet.save(SHEET)
    print('runes ok')


if __name__ == '__main__':
    main()
