"""장비 기본 유형(GEAR_KIND)별 아이콘 시트 assets/ui/gear.png 생성 (v128).

사용: python tools/build_gear_kinds.py <crawl-ref/source/rltiles 경로>
유형마다 3칸(일반/상급/정예 이름 단계). 9열 × 16행, 칸당 64px. 순서는 app.js의 GEAR_ICO와 같아야 한다.
그림: Dungeon Crawl Stone Soup 타일(CC0). 서클릿·티아라·띠·허리띠는 DCSS에 없어 같은 양식으로 코드에서 그린다(CC0).
'파일|hue' 는 색조를 돌린 변형.
"""
import sys, colorsys
from pathlib import Path
from PIL import Image, ImageDraw

R = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent.parent / 'assets/ui/gear.png'
I, A, W = 'item/', 'item/armour/', 'item/weapon/'
H, S, ST, AR, BK = A + 'headgear/', A + 'shields/', I + 'staff/', A + 'artefact/', I + 'book/'
K = (18, 12, 8, 255)

def band(metal, gem, peaks=0, wide=False):
    """서클릿(peaks=0)·티아라(peaks>0). 32px, DCSS처럼 검은 외곽선 + 3단 명암."""
    hi, mid, lo = metal
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    # 타원 띠: 위쪽 호(뒤) + 아래쪽 호(앞)
    d.ellipse([3, 11, 28, 25], outline=K, width=4)
    d.ellipse([4, 12, 27, 24], outline=lo, width=2)
    d.arc([4, 12, 27, 24], 10, 170, fill=mid, width=2)
    d.arc([5, 13, 26, 23], 20, 160, fill=hi, width=1)
    if peaks:
        for i, (px, h) in enumerate(((9, 4), (16, 8), (23, 4)) if peaks == 3 else ((8, 3), (12, 5), (16, 9), (20, 5), (24, 3))):
            d.polygon([(px - 3, 21), (px, 21 - h - 2), (px + 3, 21)], fill=K)
            d.polygon([(px - 2, 21), (px, 21 - h), (px + 2, 21)], fill=mid)
            d.line([px, 21 - h, px, 20], fill=hi)
    # 앞 보석
    gy = 20 if not peaks else 15
    d.rectangle([13, gy - 3, 19, gy + 3], fill=K)
    d.rectangle([14, gy - 2, 18, gy + 2], fill=gem[1]); d.rectangle([14, gy - 2, 15, gy - 1], fill=gem[0])
    d.point((18, gy + 2), fill=gem[2])
    if wide:  # 옆 작은 보석
        for x in (8, 24):
            d.rectangle([x - 1, 20, x + 1, 22], fill=K); d.point((x, 21), fill=gem[0])
    return im

def belt(strap, buckle, studs=None, plate=False):
    hi, mid, lo = strap
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    h = 7 if plate else 5
    for x in range(2, 30):
        y = 13 + (1 if 7 < x < 25 else 0)
        d.line([x, y - 1, x, y + h], fill=K)
    for x in range(3, 29):
        y = 13 + (1 if 7 < x < 25 else 0)
        d.line([x, y, x, y + h - 1], fill=mid); d.point((x, y), fill=hi); d.point((x, y + h - 1), fill=lo)
        if plate and x % 5 == 0:
            d.line([x, y, x, y + h - 1], fill=lo)
    if studs:
        for x in (6, 10, 22, 26):
            d.point((x, 16 if not plate else 17), fill=studs)
    bh, bm, bl = buckle
    d.rectangle([12, 10, 20, 22], fill=K); d.rectangle([13, 11, 19, 21], fill=bm)
    d.rectangle([15, 13, 17, 19], fill=K); d.line([13, 11, 19, 11], fill=bh); d.line([13, 21, 19, 21], fill=bl)
    d.line([16, 14, 16, 18], fill=bh)
    return im

def sash(cloth):
    hi, mid, lo = cloth
    im = belt(cloth, cloth); d = ImageDraw.Draw(im)
    # 매듭 + 늘어진 끝
    d.rectangle([12, 10, 20, 22], fill=K); d.ellipse([12, 11, 20, 20], fill=mid); d.point((14, 13), fill=hi)
    d.polygon([(14, 19), (11, 29), (15, 29), (17, 20)], fill=K); d.polygon([(15, 20), (12, 28), (14, 28), (16, 21)], fill=lo)
    d.polygon([(18, 19), (21, 28), (17, 28), (16, 20)], fill=K); d.polygon([(18, 20), (20, 27), (18, 27), (17, 21)], fill=mid)
    return im

GOLD = ((250, 226, 140, 255), (214, 170, 70, 255), (130, 90, 30, 255))
SILV = ((240, 244, 250, 255), (176, 186, 200, 255), (98, 104, 120, 255))
STAR = ((255, 250, 220, 255), (200, 210, 255, 255), (110, 120, 190, 255))
RUBY = ((255, 180, 180, 255), (210, 30, 50, 255), (110, 10, 20, 255))
SAPH = ((190, 220, 255, 255), (40, 90, 230, 255), (20, 40, 120, 255))
DIAM = ((255, 255, 255, 255), (190, 240, 255, 255), (100, 150, 190, 255))
EMER = ((190, 255, 200, 255), (30, 180, 80, 255), (10, 90, 40, 255))
LEA = ((170, 120, 74, 255), (122, 80, 46, 255), (72, 44, 24, 255))
DLE = ((110, 96, 90, 255), (70, 60, 58, 255), (40, 34, 34, 255))
IRON = ((200, 204, 210, 255), (130, 136, 146, 255), (70, 74, 84, 255))
DARK = ((150, 150, 160, 255), (90, 92, 104, 255), (44, 46, 56, 255))

def shotgun(wood, dark, metal, gem):
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    # Side view: stock, receiver, twin barrels, trigger guard and tier jewel.
    d.polygon([(3, 17), (8, 15), (13, 17), (12, 21), (7, 22), (3, 20)], fill=K)
    d.polygon([(4, 17), (8, 16), (12, 18), (11, 20), (7, 21), (4, 20)], fill=wood)
    d.rectangle([11, 14, 19, 21], fill=K); d.rectangle([12, 15, 18, 20], fill=dark)
    d.rectangle([13, 13, 18, 15], fill=metal); d.line([13, 14, 17, 14], fill=(255,255,255,255))
    d.rectangle([17, 14, 29, 16], fill=K); d.rectangle([18, 14, 28, 15], fill=metal)
    d.rectangle([18, 18, 29, 20], fill=K); d.rectangle([19, 18, 28, 19], fill=metal)
    d.point((28, 14), fill=(255,255,255,255)); d.point((28, 18), fill=(255,255,255,255))
    d.line([15, 20, 14, 24, 17, 24, 18, 20], fill=K, width=2)
    d.rectangle([12, 17, 13, 18], fill=gem); d.point((12, 17), fill=(255,255,255,255))
    return im

DRAW = {
    '@circlet0': lambda: band(SILV, SAPH), '@circlet1': lambda: band(SILV, DIAM, wide=True), '@circlet2': lambda: band(STAR, DIAM, wide=True),
    '@tiara0': lambda: band(GOLD, RUBY, 3), '@tiara1': lambda: band(GOLD, EMER, 5, True), '@tiara2': lambda: band(STAR, RUBY, 5, True),
    '@sash0': lambda: sash(((230, 220, 200, 255), (190, 176, 150, 255), (120, 108, 90, 255))),
    '@sash1': lambda: sash(((150, 120, 230, 255), (100, 70, 180, 255), (50, 30, 100, 255))),
    '@sash2': lambda: sash(((255, 250, 235, 255), (220, 60, 60, 255), (120, 20, 30, 255))),
    '@lbelt0': lambda: belt(LEA, IRON), '@lbelt1': lambda: belt(LEA, GOLD, studs=(240, 230, 200, 255)), '@lbelt2': lambda: belt(DLE, GOLD, studs=(120, 220, 255, 255)),
    '@pbelt0': lambda: belt(IRON, IRON, plate=True), '@pbelt1': lambda: belt(DARK, GOLD, plate=True), '@pbelt2': lambda: belt(GOLD, SILV, studs=(255, 80, 80, 255), plate=True),
    '@shotgun0': lambda: shotgun((150, 105, 65, 255), (95, 65, 42, 255), (185, 190, 190, 255), (190, 70, 42, 255)),
    '@shotgun1': lambda: shotgun((100, 130, 155, 255), (55, 72, 92, 255), (205, 215, 225, 255), (65, 150, 205, 255)),
    '@shotgun2': lambda: shotgun((195, 145, 62, 255), (100, 65, 30, 255), (255, 224, 125, 255), (220, 55, 55, 255)),
}

KINDS = [  # (kind, [tier0, tier1, tier2])
    ('cap', ['UNUSED/armour/cap1', H + 'hat_explorer', AR + 'urand_hood_assassin']),
    ('helmet', [H + 'helmet1', H + 'helmet1_ench', H + 'helmet3']),
    ('greathelm', [H + 'helmet4', H + 'helmet4_ench', H + 'helmet5_ench']),
    ('crown', [AR + 'urand_crown_of_vainglory|200', AR + 'urand_dyrovepreva', AR + 'urand_crown_of_vainglory']),
    ('circlet', ['@circlet0', '@circlet1', '@circlet2']),
    ('tiara', ['@tiara0', '@tiara1', '@tiara2']),
    ('horned', [H + 'helmet2', H + 'helmet2_ench', H + 'helmet_ego1']),
    ('pelt', [A + 'animal_skin1', A + 'animal_skin2', A + 'animal_skin3']),
    ('robe', [A + 'robe1', A + 'robe2', A + 'robe_art2']),
    ('leather', [A + 'leather_armour1', A + 'leather_armour2', A + 'leather_armour3']),
    ('chain', [A + 'chain_mail1', A + 'scale_mail1', A + 'chain_mail3']),
    ('plate', [A + 'plate1', A + 'plate2', A + 'plate3']),
    ('lgloves', [A + 'glove1', A + 'glove2', AR + 'urand_fencer']),
    ('cgloves', [A + 'glove4', A + 'glove3', A + 'glove5']),
    ('gauntlet', ['UNUSED/armour/gauntlet1', AR + 'urand_war', AR + 'urand_power_gloves']),
    ('sash', ['@sash0', '@sash1', '@sash2']),
    ('lbelt', ['@lbelt0', '@lbelt1', '@lbelt2']),
    ('pbelt', ['@pbelt0', '@pbelt1', '@pbelt2']),
    ('shoes', [A + 'boots1', A + 'boots3', AR + 'urand_seven_league_boots']),
    ('boot', [A + 'boots2', A + 'boots_ego1', A + 'boots_art1']),
    ('greaves', ['UNUSED/armour/boots_iron2', A + 'boots_ego2', A + 'boots_ego3']),
    ('ring', [I + 'ring/iron', I + 'ring/gold_blue', I + 'ring/gold_red']),
    ('relic', [I + 'scroll/scroll-yellow', I + 'amulet/copper', I + 'misc/runes/rune_tomb']),
    ('sword', [W + 'long_sword1', W + 'greatsword2', W + 'long_sword3']),
    ('axe', [W + 'war_axe1', W + 'battle_axe1', W + 'executioner_axe1']),
    ('mace', [W + 'mace1', W + 'morningstar1', W + 'mace3']),
    ('hammer', [W + 'hammer1', W + 'hammer2', W + 'hammer3']),
    ('scepter', [ST + 'staff08', W + 'mace_large3', W + 'artefact/spwpn_sceptre_of_asmodeus']),
    ('staff', [W + 'quarterstaff', ST + 'staff04', ST + 'staff-artefact2']),
    ('wand', [I + 'wand/gem_bone', I + 'wand/gem_ivory', I + 'wand/gem_lead']),
    ('dagger', [W + 'dagger', W + 'athame1', W + 'athame3']),
    ('bow', [W + 'ranged/shortbow1', W + 'ranged/longbow1', W + 'ranged/longbow3']),
    ('xbow', [W + 'ranged/arbalest1', W + 'ranged/arbalest2', W + 'ranged/triple_crossbow']),
    ('buckler', [S + 'buckler1', S + 'buckler2', S + 'buckler3']),
    ('kite', [S + 'kite_shield1', S + 'kite_shield2', S + 'kite_shield3']),
    ('tower', [S + 'tower_shield1', S + 'tower_shield2', S + 'tower_shield3']),
    ('tome', [BK + 'light_brown', BK + 'gold', BK + 'white']),
    ('censer', [I + 'misc/misc_lamp_inert', I + 'misc/misc_lamp', I + 'misc/misc_lamp|-40']),
    ('skull', [AR + 'urand_skull_of_zonguldrok|-20', AR + 'urand_skull_of_zonguldrok', AR + 'urand_skull_of_zonguldrok|150']),
    ('grim', [BK + 'dark_gray', BK + 'dark_green', BK + 'book_of_the_dead']),
    ('orb', [S + 'orb', S + 'orb_randart1', S + 'orb_randart3']),
    ('quiver', [W + 'ranged/arrow1', W + 'ranged/steel_arrow1', W + 'ranged/silver_arrow1']),
    ('knife', [W + 'dagger2', W + 'quickblade1', W + 'quickblade3']),
    ('throwax', [W + 'hand_axe1', W + 'hand_axe2', W + 'hand_axe3']),
    ('club', [W + 'club', W + 'club2', W + 'giant_spiked_club']),
    ('shotgun', ['@shotgun0', '@shotgun1', '@shotgun2']),
]

def hue(im, deg):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
                r, g, b = colorsys.hls_to_rgb((h + deg / 360) % 1, l, s)
                px[x, y] = (int(r * 255), int(g * 255), int(b * 255), a)
    return im

def load(src):
    if src.startswith('@'):
        return DRAW[src]()
    src, _, deg = src.partition('|')
    p = R / (src + '.png')
    if not p.exists():
        raise SystemExit(f'없음: {p}')
    im = Image.open(p).convert('RGBA')
    return hue(im, float(deg)) if deg else im

def cell(src):
    t = load(src); t = t.crop(t.getbbox())
    k = 3 if max(t.size) <= 17 else 2
    t = t.resize((t.width * k, t.height * k), Image.NEAREST)
    c = Image.new('RGBA', (64, 64)); c.alpha_composite(t, ((64 - t.width) // 2, (64 - t.height) // 2)); return c

COLS = 9
sheet = Image.new('RGBA', (COLS * 64, 16 * 64))
for ki, (kind, tiers) in enumerate(KINDS):
    for t, src in enumerate(tiers):
        i = ki * 3 + t; sheet.alpha_composite(cell(src), ((i % COLS) * 64, (i // COLS) * 64))
sheet.save(OUT, optimize=True)
print('GEAR_ICO=' + ','.join(k for k, _ in KINDS))
