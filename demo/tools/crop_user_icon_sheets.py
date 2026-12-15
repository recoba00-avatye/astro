"""Crop user supplied skill-tree sheets into the game's icon atlases.

Run from the repository root after placing the source sheets on the desktop.
The fixed, normalized card centers match the supplied v151 reference sheets.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DESKTOP = Path.home() / "Desktop"
UI = ROOT / "demo" / "assets" / "ui"
CELL = 64

# Visual order in the source sheets is row-major. Entries are the actual skill
# keys used by this build, so tree nodes and equipped buttons share one image.
SHEETS = {
    "궁수": ("ranger", ["trap","r_coldarrow","r_frostrain","r_freezeshot","r_glacier","rainarrow","multishot","r_firerain","firearrow","r_phoenix","r_inferno","snipe","huntmark","r_shockarrow","r_javelin","r_stormrain"], ["r_hide","r_evade","r_volley","r_aim","r_swift","r_eagle","r_focus"]),
    "힐러": ("healer", ["bolt","heal","bless","judgment","h_lance","h_radiance","nova","h_brand","fireball","h_pillar","h_purge","smite","ward","chain","h_bolts","h_storm"], ["h_zeal","h_faith","h_ember","h_med","h_judg","h_grace"]),
    "기사": ("knight", ["fist","ward","k_hammer","k_judge","k_heaven","cleave","whirl","k_flame","k_brand","k_inferno","quake","charge","bash","warcry","k_fissure","k_cataclysm"], ["k_crit","k_vigor","k_blade","k_slam","k_iron","k_rage","k_bulwark"]),
    "법사": ("sorc", ["icebolt","frostnova","blizzard","s_glacial","s_orb","thunder","s_charged","chainlight","s_nova","s_tempest","meteor","s_firebolt","s_firewall","s_flare","s_armageddon"], ["s_cold","s_shatter","s_static","s_storm","s_warm","s_ember"]),
    "강령": ("necro", ["bonespear","bonearmor","n_spirit","n_prison","n_bonestorm","curse","n_dagger","poisonnova","n_plague","n_venom","raise","corpse","n_drain","n_deathwave"], ["n_bone","n_marrow","n_hex","n_decay","n_legion","n_will","n_unholy","n_army"]),
    "야만": ("barb", ["whirlwind","execute","berserk","b_rend","b_bleed","b_massacre","leap","tremor","b_quake","b_rupture","shout","b_thunder","b_stormcry","b_godstorm"], ["b_axe","b_crit","b_iron","b_vigor","b_unyield","b_rage","b_roar"]),
    "거너": ("gunner", ["grenade","gu_incend","cluster","gu_napalm","gu_airstrike","scatter","rail","gatling","gu_shock","gu_railgun","tumble","gu_frost","gu_cryo","gu_zero"], ["g_powder","g_reload","g_trigger","g_head","g_coat","g_quick","g_dodge"]),
}


def crop_center(src: Image.Image, x: float, y: float, side: int) -> Image.Image:
    # Scale coordinates with the supplied source resolution (Gunner is half size).
    scale = src.width / 2688
    size = max(48, round(side * scale))
    cx, cy = round(x * scale), round(y * scale)
    tile = src.crop((cx-size//2, cy-size//2, cx+(size+1)//2, cy+(size+1)//2))
    tile = tile.resize((CELL, CELL), Image.Resampling.LANCZOS)
    return tile


def save_atlas(image: Image.Image, names: list[str], path: Path) -> None:
    for i, name in enumerate(names):
        image.paste(crops[name], ((i % 10) * CELL, (i // 10) * CELL))
    image.save(path, optimize=True)


crops: dict[str, Image.Image] = {}
atlas_data = json.loads((UI / "skill_icons.json").read_text(encoding="utf-8"))
names = atlas_data["icons"]
atlas = Image.open(UI / "skill_icons.png").convert("RGBA")

for sheet, (cls, active, passive) in SHEETS.items():
    src = Image.open(DESKTOP / f"{sheet}.png").convert("RGBA")
    small = cls == "gunner"
    xs = [500, 980, 1460, 1960] if small else [510, 975, 1465, 1950]
    ys = [600, 780, 960, 1110] if small else [600, 770, 940, 1110]
    # The top three framed mastery tiles are mapped to m_<class>_<branch>.
    mxs, my = ([930, 1340, 1750], 300) if small else ([930, 1350, 1755], 300)
    for i, key in enumerate(active):
        if key not in names:
            continue
        x, y = xs[i % 4], ys[i // 4]
        crops[key] = crop_center(src, x, y, 142)
    py = 1332 if small else 1350
    count = len(passive)
    lo, hi = (540, 2144) if small else (440 if count >= 8 else 520, 2440 if count >= 8 else 2180)
    pxs = [round(lo + (hi-lo) * i / max(1, count-1)) for i in range(count)]
    for i, key in enumerate(passive):
        if key in names:
            crops[key] = crop_center(src, pxs[i], py, 142)
    for i in range(3):
        key = f"m_{cls}_{i}"
        if key in names:
            crops[key] = crop_center(src, mxs[i], my, 142)

# (v158: 아래 9칸은 apply_icon_sheet_v158.py 로 받은 새 그림이 들어가 있음)
# These cards are not where the fixed grid expects them in the supplied sheets
# (the crop came out blank or half a card). They keep the framed pixel icon
# that is already in the atlas until the sheet positions are measured again.
BAD_CROPS = {"b_stormcry", "n_drain", "n_legion", "n_will", "n_army", "gu_cryo", "n_deathwave", "n_bone", "n_decay"}
for key in BAD_CROPS:
    crops.pop(key, None)

for key, tile in crops.items():
    i = names.index(key)
    atlas.paste(tile, ((i % 10) * CELL, (i // 10) * CELL))
# 256-colour palette keeps the painted tiles visually identical at 64 px and cuts the file ~1.7 MB -> ~0.4 MB.
atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(UI / "skill_icons.png", optimize=True)

# Attack control strip follows the class order used by the character picker.
basic_src = Image.open(DESKTOP / "평타.png").convert("RGBA")
basic = Image.new("RGBA", (CELL * 7, CELL), (0, 0, 0, 0))
basic_x = [510, 780, 1060, 1340, 1600, 1900, 2180]
for i, x in enumerate(basic_x):
    basic.paste(crop_center(basic_src, x, 756, 224), (i * CELL, 0))
basic.save(UI / "basic_icons.png", optimize=True)

potion_src = Image.open(DESKTOP / "물약.png").convert("RGBA")
potion = Image.new("RGBA", (CELL * 2, CELL), (0, 0, 0, 0))
for i, x in enumerate((900, 1800)):
    potion.paste(crop_center(potion_src, x, 810, 572), (i * CELL, 0))
potion.save(UI / "potion_icons.png", optimize=True)
print(f"Updated {len(crops)} skill/tree icons and generated 7 attacks + 2 potions")
