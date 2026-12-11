"""야영지(마을) 바닥·소품, 공용 보물상자, 성소 제단, 포털 그림을 만든다.

원본 (게임 폴더에는 넣지 않고 내려받아 경로로 넘긴다):
  LPC Tile Atlas  https://opengameart.org/content/lpc-tile-atlas  (CC-BY-SA 3.0 / GPL 3.0)
    Atlas_0.zip 의 terrain_atlas.png, base_out_atlas.png, 같은 페이지의 build_atlas_0.png
  Dungeon Crawl Stone Soup rltiles  https://github.com/crawl/crawl  (CC0)
    crawl-ref/source/rltiles/dngn/altars/*.png, dngn/gateways/portal.png

사용법: python -I tools/generate_town_art.py <LPC 폴더> <DCSS 폴더(altars/, gateways/)>
"""
import random
import sys
from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[1] / 'assets'
TILE, COLS, ROWS = 32, 64, 46
# app.js townLayout 와 같은 걸을 수 있는 공터 (타일 좌표, 끝 포함)
WX0, WY0, WX1, WY1 = 21, 14, 43, 32


def load(p):
    return Image.open(p).convert('RGBA')


class Terrain:
    """LPC 지형 블록(3x6 타일) 자동 타일링."""

    def __init__(self, atlas, bx, by):
        self.a, self.bx, self.by = atlas, bx, by

    def t(self, c, r):
        x, y = self.bx + c * TILE, self.by + r * TILE
        return self.a.crop((x, y, x + TILE, y + TILE))

    def paint(self, img, cells, rng):
        has = lambda x, y: (x, y) in cells
        for (x, y) in cells:
            n, s, w, e = has(x, y - 1), has(x, y + 1), has(x - 1, y), has(x + 1, y)
            if not n and not w: tile = self.t(0, 2)
            elif not n and not e: tile = self.t(2, 2)
            elif not s and not w: tile = self.t(0, 4)
            elif not s and not e: tile = self.t(2, 4)
            elif not n: tile = self.t(1, 2)
            elif not s: tile = self.t(1, 4)
            elif not w: tile = self.t(0, 3)
            elif not e: tile = self.t(2, 3)
            elif not has(x + 1, y + 1): tile = self.t(1, 0)
            elif not has(x - 1, y + 1): tile = self.t(2, 0)
            elif not has(x + 1, y - 1): tile = self.t(1, 1)
            elif not has(x - 1, y - 1): tile = self.t(2, 1)
            else: tile = self.t(rng.randrange(3), 5) if rng.random() < .3 else self.t(1, 3)
            img.alpha_composite(tile, (x * TILE, y * TILE))


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def build_town(lpc):
    terr, base, build = load(lpc / 'terrain_atlas.png'), load(lpc / 'base_out_atlas.png'), load(lpc / 'build_atlas_0.png')
    rng = random.Random(4242)
    img = Image.new('RGBA', (COLS * TILE, ROWS * TILE), (0, 0, 0, 255))
    grass = Terrain(terr, 672, 0)
    for y in range(ROWS):
        for x in range(COLS):
            img.alpha_composite(grass.t(rng.randrange(3), 5) if rng.random() < .35 else grass.t(1, 3), (x * TILE, y * TILE))
    # 공터(밝은 흙) + 십자 길(어두운 흙)
    clearing = rect(WX0 - 1, WY0 - 1, WX1 + 1, WY1 + 1) - {(WX0 - 1, WY0 - 1), (WX1 + 1, WY0 - 1), (WX0 - 1, WY1 + 1), (WX1 + 1, WY1 + 1)}
    Terrain(terr, 480, 0).paint(img, clearing, rng)
    path = rect(31, WY0, 33, WY1) | rect(WX0 + 1, 22, WX1 - 1, 24) | rect(29, 21, 35, 26)
    Terrain(terr, 576, 0).paint(img, path, rng)

    S = lambda a, x, y, w, h: a.crop((x, y, x + w, y + h))
    pine = Image.new('RGBA', (96, 128))
    pine.alpha_composite(S(terr, 816, 604, 64, 46), (16, 80))   # 밑동+그림자
    pine.alpha_composite(S(terr, 772, 485, 86, 92), (5, 0))     # 잎
    spr = {
        'pine': pine, 'oak': S(terr, 928, 900, 96, 124), 'birch': S(terr, 864, 928, 64, 96),
        'bush': S(terr, 864, 398, 96, 84), 'bush2': S(terr, 768, 398, 96, 84),
        'stump': S(terr, 391, 395, 50, 41), 'rock': S(terr, 960, 683, 32, 48), 'rockbig': S(terr, 864, 750, 64, 48),
        'mush': S(terr, 864, 896, 32, 32), 'cattail': S(terr, 834, 926, 28, 58),
        'tent': S(build, 418, 517, 124, 150), 'fence': S(build, 768, 513, 128, 25),
        'cart': S(build, 608, 680, 64, 45), 'haycart': S(build, 680, 676, 80, 55), 'hay': S(build, 352, 656, 64, 64),
        'sign_bag': S(build, 640, 644, 24, 24), 'sign_sword': S(build, 552, 644, 24, 24), 'sign_mix': S(build, 584, 644, 48, 24),
        'torch': S(build, 936, 708, 16, 32), 'cross': S(terr, 481, 678, 30, 45), 'barrel': S(base, 578, 458, 28, 38), 'barrel2': S(base, 610, 474, 28, 38),
        'bucket': S(base, 485, 453, 21, 24), 'post': S(build, 400, 524, 13, 65),
        'pebble1': S(terr, 674, 675, 28, 27), 'pebble2': S(terr, 704, 688, 22, 12), 'pebble3': S(terr, 736, 678, 26, 12),
    }
    blocked = set()
    props = []  # (바닥 y px, x px 중앙, 이름)

    def put(name, cx, by, block=None):
        props.append((by, cx, name))
        if block: blocked.update(block)

    # 숲 테두리: 공터 바깥에 나무를 촘촘히
    for y in range(0, ROWS + 4, 2):
        for x in range(-1, COLS + 1, 2):
            inside = WX0 - 3 <= x <= WX1 + 3 and WY0 - 2 <= y <= WY1 + 5
            if inside or rng.random() < .12: continue
            kind = rng.choice(['pine', 'pine', 'oak', 'birch', 'pine', 'bush'])
            put(kind, x * TILE + 16 + rng.randint(-10, 10), y * TILE + 30 + rng.randint(-8, 8))
    # 공터 가장자리 덤불·바위
    for x in range(WX0 - 2, WX1 + 3, 3):
        put(rng.choice(['bush', 'bush2']), x * TILE + rng.randint(0, 20), (WY0 - 1) * TILE + 20)
    for y in range(WY0, WY1 + 2, 3):
        put(rng.choice(['bush', 'bush2', 'pine']), (WX0 - 2) * TILE + rng.randint(-6, 6), y * TILE + 28)
        put(rng.choice(['bush', 'bush2', 'pine']), (WX1 + 3) * TILE + rng.randint(-6, 6), y * TILE + 28)
    for x in range(WX0 - 1, WX1 + 2, 4):
        put(rng.choice(['rockbig', 'bush2', 'stump']), x * TILE + rng.randint(0, 24), (WY1 + 3) * TILE + 10)

    # 북쪽 울타리
    for x in range(WX0, WX1 - 2, 4):
        if 29 <= x <= 33: continue
        put('fence', x * TILE + 64, (WY0) * TILE + 8, rect(x, WY0, x + 3, WY0))
    # 상인·점쟁이 천막 (NPC 바로 뒤)
    put('tent', 25 * TILE + 26, 18 * TILE - 2, rect(24, WY0, 27, 17))
    put('tent', 38 * TILE + 46, 18 * TILE - 2, rect(37, WY0, 40, 17))
    put('sign_bag', 23 * TILE + 8, 18 * TILE + 4, {(23, 17)})
    put('post', 23 * TILE + 8, 18 * TILE + 8)
    put('barrel', 28 * TILE + 14, 17 * TILE + 30, {(28, 17)})
    put('bucket', 29 * TILE + 6, 17 * TILE + 30)
    put('sign_mix', 41 * TILE + 26, 18 * TILE + 4, {(41, 17)})
    # 용병대장: 짐수레·건초
    put('haycart', 22 * TILE + 26, 20 * TILE + 20, {(21, 19), (22, 19), (23, 19)})
    put('barrel2', 21 * TILE + 16, 24 * TILE + 4, {(21, 23)})
    # 대장장이: 수레·통·칼 간판
    put('cart', 42 * TILE + 10, 27 * TILE + 26, {(41, 27), (42, 27), (43, 27)})
    put('barrel', 43 * TILE + 14, 24 * TILE + 26, {(43, 24)})
    put('sign_sword', 42 * TILE + 16, 24 * TILE + 4, {(42, 23)})
    put('post', 42 * TILE + 16, 24 * TILE + 8)
    # 창고 옆 통
    put('barrel2', 22 * TILE + 14, 27 * TILE + 24, {(22, 27)})
    put('barrel', 21 * TILE + 18, 27 * TILE + 30, {(21, 27)})
    # 모닥불 둘레 돌, 통나무
    fx, fy = 32 * TILE, int(23.7 * TILE) + 2
    for i, (dx, dy) in enumerate([(-22, -2), (-14, 8), (0, 11), (14, 8), (22, -2), (12, -9), (-12, -9)]):
        put(['pebble2', 'pebble3'][i % 2], fx + dx, fy + dy)
    put('stump', fx - 58, fy + 4)
    put('stump', fx + 60, fy - 6)
    # 정복자의 비석 (app.js NPC_DEFS paragon x:-120,y:200)
    put('cross', 1024 - 120, 736 + 200 + 2, {(28, 29)})
    # 포털 양옆 횃불
    put('torch', 29 * TILE + 16, 32 * TILE + 8, {(29, 31)})
    put('torch', 35 * TILE + 16, 32 * TILE + 8, {(35, 31)})
    # 잔잔한 장식
    for _ in range(26):
        x, y = rng.randint(4, COLS - 5), rng.randint(3, ROWS - 4)
        if WX0 - 2 <= x <= WX1 + 2 and WY0 - 2 <= y <= WY1 + 2: continue
        put(rng.choice(['mush', 'rock', 'pebble1', 'cattail']), x * TILE + 16, y * TILE + 28)

    for by, cx, name in sorted(props):
        sp = spr[name]
        img.alpha_composite(sp, (int(cx - sp.width / 2), int(by - sp.height)))
    # 밤 분위기: 살짝 어둡고 차갑게
    img = ImageEnhance.Brightness(img).enhance(.72)
    img = ImageEnhance.Color(img).enhance(.82)
    out = img.convert('RGB').quantize(colors=192, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    (ROOT / 'town').mkdir(exist_ok=True)
    out.save(ROOT / 'town' / 'town.png', optimize=True)
    blocked = {(x, y) for (x, y) in blocked if WX0 <= x <= WX1 and WY0 <= y <= WY1}
    print('blocked', sorted(blocked))


def build_chest(lpc):
    build = load(lpc / 'build_atlas_0.png')
    sheet = Image.new('RGBA', (64, 32))
    sheet.alpha_composite(build.crop((480, 672, 512, 704)), (0, 0))   # 닫힘
    sheet.alpha_composite(build.crop((480, 704, 512, 736)), (32, 0))  # 열림
    # 던전 톤에 맞게 채도·밝기를 조금 낮춘다
    sheet = ImageEnhance.Brightness(ImageEnhance.Color(sheet).enhance(.8)).enhance(.9)
    sheet.save(ROOT / 'tiles' / 'chest.png', optimize=True)


SHRINE_ALTARS = {  # app.js SHRINES 순서
    'combat': [f'makhleb_flame{i}' for i in range(1, 9)],
    'armor': ['okawaru'],
    'exp': [f'dithmenos{i}' for i in range(1, 5)],
    'speed': ['pakellas1'],
    'fortune': ['gozag0', 'gozag1', 'gozag2'],
    'refill': ['elyvilon'],
}


def build_shrines(dcss):
    keys = list(SHRINE_ALTARS)
    sheet = Image.new('RGBA', (8 * 32, (len(keys) + 1) * 32))
    for r, k in enumerate(keys):
        frames = [load(dcss / 'altars' / f'{n}.png') for n in SHRINE_ALTARS[k]]
        for c in range(8):
            sheet.alpha_composite(frames[c % len(frames)], (c * 32, r * 32))
        used = ImageEnhance.Brightness(ImageEnhance.Color(frames[0]).enhance(0)).enhance(.55)
        sheet.alpha_composite(used, (r * 32, len(keys) * 32))
    sheet.save(ROOT / 'tiles' / 'shrines.png', optimize=True)


def build_portal(dcss):
    load(dcss / 'gateways' / 'portal.png').save(ROOT / 'tiles' / 'portal.png', optimize=True)


if __name__ == '__main__':
    lpc, dcss = Path(sys.argv[1]), Path(sys.argv[2])
    build_town(lpc)
    build_chest(lpc)
    build_shrines(dcss)
    build_portal(dcss)
