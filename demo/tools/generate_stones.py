"""Pixel-art gem and rune-stone icons for Ashen Relic (original art, CC0 — drawn by code, no external assets).

Output: assets/ui/stones.png, 8 columns x 5 rows of 64x64 cells.
  rows 0-2: gems by grade (0 = 보석 조각 / shard, 1 = 다듬은 원석 / rough cut, 2 = 완벽한 보석 / perfect),
            columns follow GEM_ORDER below.
  rows 3-4: rune stones 0..9 (재 … 잔광), drawn as pebbles → engraved stones → veined crystals → glowing relic crystal.
Run: python tools/generate_stones.py  (from demo/)
"""
import math, random
from PIL import Image, ImageDraw

GEM_ORDER = [('ruby', '#ff4a5e'), ('sapphire', '#4f86ff'), ('topaz', '#ffc44a'), ('emerald', '#36d47a'),
             ('amethyst', '#b866ff'), ('diamond', '#e8f4ff'), ('skull', '#d9d2c0')]
RUNES = [('ash', '#cfc6b4'), ('ember', '#ff9a4a'), ('oath', '#e8c26a'), ('dawn', '#ffe8a0'), ('grave', '#a8b5a8'),
         ('frost', '#a8e0ff'), ('blood', '#ff5a5a'), ('abyss', '#c27aff'), ('sanct', '#fff6d0'), ('relic', '#ffd36a')]
B = 32  # drawn at 32px, scaled x2 (nearest) to 64px cells


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, f):
    if f >= 1:
        return tuple(min(255, int(v + (255 - v) * (f - 1))) for v in c) + (255,)
    return tuple(int(v * f) for v in c) + (255,)


def in_poly(x, y, pts):
    ins = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]; xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
            ins = not ins
        j = i
    return ins


def fill_poly(px, pts, col_fn):
    for y in range(B):
        for x in range(B):
            if in_poly(x + .5, y + .5, pts):
                c = col_fn(x, y)
                if c:
                    px[x, y] = c


def outline(img):
    src = img.copy(); sp = src.load(); p = img.load()
    for y in range(B):
        for x in range(B):
            if sp[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < B and 0 <= ny < B and sp[nx, ny][3] > 0:
                        p[x, y] = (12, 9, 8, 255); break


def gem(col, grade, skull=False):
    img = Image.new('RGBA', (B, B), (0, 0, 0, 0)); px = img.load(); c = hexrgb(col)
    cx, cy = 16, 17
    if grade == 0:  # jagged shard
        pts = [(11, 21), (13, 12), (17, 9), (21, 14), (20, 22), (15, 24)]
        fill_poly(px, pts, lambda x, y: shade(c, .55 + .35 * ((x - 11) < (y - 9) * .6)) if (x + y) % 7 else shade(c, .5))
        for x, y in ((15, 12), (16, 13), (14, 14)):
            px[x, y] = shade(c, 1.35)
    elif grade == 1:  # rough cut, uneven facets
        pts = [(9, 15), (12, 10), (20, 9), (24, 14), (22, 22), (16, 25), (10, 21)]
        def f(x, y):
            if y < 13: return shade(c, 1.15)
            if x < 14: return shade(c, .75)
            if x > 19: return shade(c, .6)
            return shade(c, .9)
        fill_poly(px, pts, f)
        for x, y in ((13, 11), (14, 11), (12, 12)):
            px[x, y] = shade(c, 1.5)
    else:  # perfect brilliant cut
        r = 10
        pts = [(cx + r * math.cos(a), cy - 1 + r * .95 * math.sin(a)) for a in [i * math.pi / 4 + math.pi / 8 for i in range(8)]]
        def f(x, y):
            dx, dy = x - cx, y - cy + 1
            ang = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
            ring = abs(dx) + abs(dy) < 6
            if ring: return shade(c, 1.25 if dy < 0 else 1.0)
            k = int(ang * 8) % 2
            return shade(c, (.95 if k else .7) * (1.1 if dy < 0 else .85))
        fill_poly(px, pts, f)
        for x, y in ((cx - 3, cy - 5), (cx - 2, cy - 5), (cx - 3, cy - 4)):
            px[x, y] = (255, 255, 255, 255)
    if skull:
        for x, y in ((14, 15), (18, 15), (16, 18), (15, 20), (17, 20)):
            if px[x, y][3]: px[x, y] = (40, 30, 28, 255)
    outline(img)
    if grade == 2:  # sparkle
        for d in range(-3, 4):
            for x, y in ((24 + d, 8), (24, 8 + d)):
                if 0 <= x < B and 0 <= y < B and px[x, y][3] == 0:
                    px[x, y] = (255, 255, 240, 255 - abs(d) * 60)
    return img


def rune(col, t):
    rnd = random.Random(t * 97 + 5)
    img = Image.new('RGBA', (B, B), (0, 0, 0, 0)); px = img.load(); c = hexrgb(col)
    tier = 0 if t <= 2 else 1 if t <= 5 else 2 if t <= 8 else 3
    stone = [(92, 86, 80), (104, 98, 92), (70, 74, 88), (40, 34, 52)][tier]
    n = 9
    rad = [9 + rnd.uniform(-1.5, 1.5) for _ in range(n)]
    pts = [(16 + rad[i] * math.cos(i * 2 * math.pi / n) * 1.05, 17 + rad[i] * .85 * math.sin(i * 2 * math.pi / n)) for i in range(n)]
    def f(x, y):
        dx, dy = x - 16, y - 17
        lit = 1.2 - .05 * (dx + dy)
        base = stone
        if tier >= 2 and (x * 3 + y * 5) % 11 == 0:  # crystal veins
            return shade(c, .9)
        if tier == 3:
            base = tuple(int(stone[i] * .5 + c[i] * .5) for i in range(3))
        return shade(base, max(.45, min(1.3, lit * .8)))
    fill_poly(px, pts, f)
    # engraved glyph (vertical stroke + two branches, varies per rune)
    g = rnd.randint(0, 3)
    strokes = [[(16, 11), (16, 23)], [(12, 13), (20, 21)], [(12, 21), (20, 13)], [(13, 17), (19, 17)]]
    lines = [strokes[0], strokes[1 + g % 3]] + ([strokes[(g + 2) % 4]] if t >= 3 else [])
    glow = shade(c, 1.2 if tier >= 1 else .9)
    for (x0, y0), (x1, y1) in lines:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps); y = round(y0 + (y1 - y0) * s / steps)
            if px[x, y][3]:
                px[x, y] = glow if tier else shade(stone, .55)
    if tier >= 2:  # crystal tip poking out
        for i in range(5):
            for j in range(i + 1):
                x, y = 22 + j - i // 2, 6 + i
                if 0 <= x < B: px[x, y] = shade(c, 1.1 - i * .07)
    outline(img)
    if tier == 3:
        for d in range(-4, 5):
            for x, y in ((7 + d, 7), (7, 7 + d)):
                if 0 <= x < B and 0 <= y < B and px[x, y][3] == 0:
                    px[x, y] = (255, 240, 180, 255 - abs(d) * 50)
    return img


sheet = Image.new('RGBA', (8 * 64, 5 * 64), (0, 0, 0, 0))
for g in range(3):
    for i, (k, col) in enumerate(GEM_ORDER):
        sheet.paste(gem(col, g, k == 'skull').resize((64, 64), Image.NEAREST), (i * 64, g * 64))
for t, (k, col) in enumerate(RUNES):
    sheet.paste(rune(col, t).resize((64, 64), Image.NEAREST), ((t % 8) * 64, (3 + t // 8) * 64))
sheet.save('assets/ui/stones.png', optimize=True)
print('assets/ui/stones.png', sheet.size)
