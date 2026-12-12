"""장비·소모품 아이콘을 Dungeon Crawl Stone Soup(CC0) 도트 타일로 교체한다 (v127).

사용: python tools/apply_dcss_items.py <crawl-ref/source/rltiles 경로>
assets/ui/icons.png(16×11칸, 칸당 64px)의 장비·아이템 칸만 바꾸고 스킬 칸은 그대로 둔다.
32px 타일을 정수배(2배, 아주 작은 그림은 3배) 최근접 확대해 칸 가운데에 놓는다.
허리띠·열쇠는 DCSS에 없어 같은 팔레트로 코드에서 그린다(CC0).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

R = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent.parent / 'assets/ui/icons.png'
I, A, W = 'item/', 'item/armour/', 'item/weapon/'
H, S, ST, AR = A + 'headgear/', A + 'shields/', I + 'staff/', A + 'artefact/'

def draw_belt():
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    K = (20, 14, 10, 255)
    # 띠 (살짝 휜 가죽)
    for x in range(3, 29):
        y = 14 + (1 if 8 < x < 24 else 0)
        d.rectangle([x, y - 1, x, y + 4], fill=K)
    for x in range(4, 28):
        y = 14 + (1 if 8 < x < 24 else 0)
        d.line([x, y, x, y + 3], fill=(122, 78, 44, 255)); d.point((x, y), fill=(160, 108, 64, 255)); d.point((x, y + 3), fill=(78, 48, 28, 255))
    for x in (7, 11, 21, 25):
        d.point((x, 16), fill=(220, 190, 120, 255))
    # 버클
    d.rectangle([12, 11, 19, 20], fill=K); d.rectangle([13, 12, 18, 19], fill=(214, 176, 84, 255))
    d.rectangle([14, 13, 17, 18], fill=(70, 44, 24, 255)); d.line([15, 14, 15, 17], fill=(240, 220, 150, 255))
    d.line([13, 12, 18, 12], fill=(250, 230, 160, 255))
    return im

def draw_key():
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im)
    K, G, L, D = (20, 14, 10, 255), (196, 150, 64, 255), (246, 214, 130, 255), (120, 82, 30, 255)
    d.ellipse([4, 5, 14, 15], fill=K); d.ellipse([5, 6, 13, 14], fill=G); d.ellipse([7, 8, 11, 12], fill=K)
    d.point((7, 7), fill=L); d.point((6, 8), fill=L)
    for i in range(14):  # 대각선 자루
        x, y = 12 + i, 12 + i
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=K)
    for i in range(14):
        x, y = 12 + i, 12 + i
        d.point((x, y), fill=G); d.point((x, y - 1), fill=L if i % 3 == 0 else G); d.point((x - 1, y), fill=D)
    for bx, by in ((20, 24), (23, 27)):  # 이빨
        d.rectangle([bx - 3, by - 1, bx, by + 2], fill=K); d.rectangle([bx - 2, by, bx - 1, by + 1], fill=G)
    return im

SPECIAL = {'@belt': draw_belt, '@key': draw_key}

# 칸 번호 → 타일 (app.js ICO.S / ICO.G 순서 그대로; 각 묶음 마지막 칸은 전설급 그림)
MAP = {
    0: '@key', 1: I + 'book/cyan.png', 2: I + 'potion/ruby.png', 3: I + 'potion/brilliant_blue.png', 4: I + 'gold/09.png',
    5: I + 'misc/misc_box_of_beasts.png',
    6: I + 'gem/tomb_found_whole.png', 7: I + 'gem/shoals_found_whole.png', 8: I + 'gem/snake_found_whole.png',
    9: I + 'gem/orc_found_whole.png', 10: I + 'gem/depths_found_whole.png',
    # v131: 자원 물약 (분노 = 주황, 집중 = 초록; 마나는 3번 파란 물약)
    174: I + 'potion/orange.png', 175: I + 'potion/emerald.png',
}
G = {
    54: [W + f for f in ('long_sword1', 'long_sword2', 'falchion1', 'mace1', 'mace2', 'hammer1', 'flail1', 'morningstar1',
                         'mace3', 'war_axe1', 'broad_axe1', 'greatsword1', 'blessed_blade')],          # w_k
    67: [W + 'quarterstaff', W + 'mace_large1', ST + 'staff07', ST + 'staff08'],                       # w_h
    71: [S + 'buckler1', S + 'kite_shield1', S + 'tower_shield2', S + 'kite_shield3'],                 # sh
    75: [I + 'book/gold'],                                                                            # tome
    76: [H + 'helmet1', H + 'helmet_ego2'],                                                           # helm_k
    78: ['UNUSED/armour/cap1', H + 'elven_leather_helm', H + 'hat2', AR + 'urand_dyrovepreva'],        # helm_h
    82: [A + 'ring_mail1', A + 'chain_mail1', A + 'plate2'],                                          # armor_k
    85: [A + 'robe1', A + 'robe2', A + 'robe_ego2', A + 'robe_art1'],                                 # armor_h
    89: [A + 'glove3', A + 'glove4', A + 'glove5'],                                                   # gloves_k
    92: [A + 'glove1', A + 'glove2', AR + 'urand_fencer', AR + 'urand_power_gloves'],                 # gloves_h
    96: ['@belt'],                                                                                    # belt
    97: ['UNUSED/armour/boots_iron2', A + 'boots_ego1', A + 'boots_ego2', A + 'boots_ego3'],          # boots_k
    101: [A + 'boots1', A + 'boots3', A + 'boots_art1', AR + 'urand_slippers'],                       # boots_h
    105: [I + 'ring/' + f for f in ('iron', 'silver', 'gold', 'ruby', 'emerald', 'diamond', 'gold_blue', 'gold_green',
                                     'opal', 'gold_red')],                                             # ring
    115: [I + 'amulet/' + f for f in ('bone', 'silver', 'copper', 'golden')],                         # relic
    119: [I + 'misc/runes/' + f for f in ('rune_dis', 'rune_gehenna', 'rune_cocytus', 'rune_tartarus',
                                         'rune_spider', 'rune_tomb', 'rune_abyss', 'rune_vaults')],     # rune(예비)
    127: [I + 'talisman/' + f for f in ('scarab', 'jade', 'sphinx', 'dragon')],                       # charm
    143: [ST + 'staff06', ST + 'staff03', W + 'artefact/spwpn_sceptre_of_torment'],  # w_n
    146: [W + 'ranged/shortbow1', W + 'ranged/longbow2', W + 'artefact/urand_storm_bow'],             # w_r
    149: [ST + 'staff04', ST + 'staff05', ST + 'staff09', ST + 'staff-artefact2'],                    # w_s
    153: [W + 'war_axe1', W + 'broad_axe2', W + 'hammer2', W + 'executioner_axe1', W + 'artefact/urand_axe_of_woe'],  # w_b
    158: [W + 'dagger2', W + 'short_sword2'],                                                         # off_r
    160: [W + 'hand_axe1', W + 'club', W + 'hammer3', W + 'morningstar2'],                            # off_b
    164: [H + 'hat_archer', H + 'hat_archer2'],                                                       # helm_l
    166: [A + 'leather_armour1', A + 'leather_armour2', A + 'troll_leather_armour'],                  # armor_l
    169: [A + 'glove1', A + 'glove2'],                                                                # gloves_l
    171: [A + 'boots2', A + 'boots1', A + 'boots3'],                                                  # boots_l
}
# 스킬·특성·UI 문양 (gui/spells·invocations·abilities에서 이름으로 찾음)
# 다른 스킬이 ICO.S 칸을 빌려 쓰므로(예: chainlight→smite) 원래 그림의 뜻(번개·눈송이 등)을 유지한다
SK = {'bolt': 'bolt_of_light', 'nova': 'iskenderuns_mystic_blast', 'heal': 'heal_wounds', 'smite': 'lightning_bolt', 'fireball': 'fireball',
      'ward': 'tso_divine_shield', 'chain': 'chain_lightning', 'judgment': 'holy_flames', 'bless': 'tso_bless_weapon',
      'cleave': 'sure_blade', 'quake': 'shatter', 'charge': 'ru_power_leap', 'fist': 'trog_hand', 'warcry': 'battlecry',
      'whirl': 'airstrike', 'bash': 'okawaru_duel', 'h_zeal': 'okawaru_heroism', 'h_judg': 'zin_recite',
      'h_ember': 'inner_flame', 'h_pyre': 'tso_cleansing_flame', 'h_med': 'elyvilon_lesser_healing',
      'h_faith': 'elyvilon_purification', 'h_grace': 'zin_vitalisation', 'k_blade': 'okawaru_gift_weapon',
      'k_crit': 'lehudibs_crystal_spear', 'k_rage': 'berserker_rage', 'k_slam': 'seismic_stomp',
      'k_iron': 'okawaru_gift_armour', 'k_vigor': 'elyvilon_aura_of_vigour', 'k_bulwark': 'zin_sanctuary',
      'tab_신성': 'holy_breath', 'tab_정화': 'elyvilon_heal_self', 'tab_수호': 'tso_divine_warrior',
      'tab_검술': 'okawaru_finesse', 'tab_투지': 'trog_berserk', 'attr': 'might', 'ui_skull': 'symbol_of_torment',
      'ui_eye': 'ashenzari_scry', 'ui_target': 'portal_projectile', 'ui_runner': 'haste', 'ui_portal': 'passage_of_golubria',
      'ui_snow': 'freeze', 'ui_q': 'mass_confusion', 'sk_arrows': 'thorn_volley', 'sk_multi': 'scattershot',
      'sk_skullx': 'agony', 'sk_bow': 'poison_arrow', 'sk_down': 'jump', 'sk_axes': 'bestial_takedown',
      'sk_claw': 'ensnare', 'sk_chev': 'summon_undead', 'sk_drip': 'sublimation_of_blood',
      'sk_hand': 'vampiric_draining', 'sk_flame': 'sticky_flame', 'sk_bolt2': 'ice_storm'}
import re, json
S_IDX = json.loads(re.search(r'const ICO=(\{.*?\}\}),ICO_IMG', (OUT.parent.parent.parent / 'app.js').read_text(encoding='utf-8')).group(1))['S']
GUI = {p.stem: p for p in sorted((R / 'gui').rglob('*.png'))}
for k, stem in SK.items():
    if stem not in GUI:
        raise SystemExit(f'스킬 타일 없음: {stem}')
    MAP[S_IDX[k]] = str(GUI[stem].relative_to(R))

for start, lst in G.items():
    for i, f in enumerate(lst):
        MAP[start + i] = f

def load(src):
    if src.startswith('@'):
        return SPECIAL[src]()
    p = R / (src if src.endswith('.png') else src + '.png')
    if not p.exists():
        cand = sorted(p.parent.glob(p.stem.replace('rune_', '') + '*.png')) or sorted(p.parent.glob('*' + p.stem.split('_')[-1] + '*.png'))
        if not cand:
            raise SystemExit(f'없음: {p}')
        p = cand[0]
    return Image.open(p).convert('RGBA')

def cell(src):
    t = load(src)
    if src.startswith('gui/'):  # 주문 문양은 테두리째 2배
        c = Image.new('RGBA', (64, 64)); c.alpha_composite(t.resize((64, 64), Image.NEAREST)); return c
    bb = t.getbbox(); t = t.crop(bb)
    k = 3 if max(t.size) <= 17 else 2
    t = t.resize((t.width * k, t.height * k), Image.NEAREST)
    c = Image.new('RGBA', (64, 64)); c.alpha_composite(t, ((64 - t.width) // 2, (64 - t.height) // 2))
    return c

sheet = Image.open(OUT).convert('RGBA')
for idx, src in sorted(MAP.items()):
    x, y = (idx % 16) * 64, (idx // 16) * 64
    sheet.paste(Image.new('RGBA', (64, 64)), (x, y)); sheet.alpha_composite(cell(src), (x, y))
sheet.save(OUT, optimize=True)
print(f'{len(MAP)}칸 교체 → {OUT}')
