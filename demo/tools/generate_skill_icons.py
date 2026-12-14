"""Rebuild every class skill and talent icon as original pixel art.

Run at the repository root. The script reads active skill definitions and
talent-tree nodes from app.js, updates the browser's ordered atlas map, then
writes a 10-column, 64px-cell atlas. All artwork is drawn at native 32px and
scaled with nearest-neighbor sampling.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app.js"
OUT = ROOT / "assets" / "ui"
CELL, COLS = 64, 10
BASE = ["bolt", "nova", "heal", "smite", "fireball", "ward", "chain", "judgment", "bless",
        "cleave", "quake", "charge", "fist", "warcry", "whirl", "bash"]
ALIASES = ["sk_arrows", "sk_multi", "sk_skullx", "sk_bow", "sk_down", "sk_axes", "sk_claw",
           "sk_chev", "sk_drip", "sk_hand", "sk_flame", "sk_bolt2", "warp", "g_meteor",
           "g_chain", "g_nova", "g_cry", "raise", "chainlight", "frostnova", "firearrow",
           "bonespear", "poisonnova", "rainarrow", "multishot", "snipe", "meteor", "blizzard",
           "thunder", "plague", "tele", "leap", "whirlwind", "shout", "zeal", "corpse", "bonearmor"]

# Named silhouettes make class skills immediately distinguishable; palettes
# follow each class and element, while this table controls the actual object.
MOTIF = {
    "bolt":"lightning", "nova":"burst", "heal":"cross", "smite":"radiant_spear", "fireball":"fire_orb",
    "ward":"shield", "chain":"chain", "judgment":"scales_eye", "bless":"star_cross", "cleave":"sword_slash",
    "quake":"earth_crack", "charge":"dash_arrow", "fist":"gauntlet", "warcry":"horn_wave", "whirl":"spin_blade", "bash":"shield_burst",
    "h_zeal":"winged_blade", "h_judg":"scales_eye", "h_ember":"ember", "h_pyre":"fire_pillar", "h_med":"meditation",
    "h_faith":"heart_shield", "h_grace":"halo_wings", "h_lance":"radiant_spear", "h_radiance":"sunburst", "h_brand":"holy_brand",
    "h_pillar":"fire_pillar", "h_purge":"purge_flame", "h_bolts":"bolt_rain", "h_storm":"holy_storm",
    "k_blade":"sword", "k_crit":"crossed_daggers", "k_rage":"rage_flame", "k_slam":"hammer_slam", "k_iron":"iron_shield",
    "k_vigor":"heart", "k_bulwark":"tower_shield", "k_hammer":"holy_hammer", "k_judge":"scales_eye", "k_heaven":"heaven_wings",
    "k_flame":"flame_sword", "k_brand":"flame_ring", "k_inferno":"inferno_sword", "k_fissure":"earth_fissure", "k_cataclysm":"cataclysm",
    "s_glacial":"ice_spear", "s_orb":"frost_orb", "s_charged":"charged_orb", "s_nova":"lightning_ring", "s_tempest":"thunderstorm",
    "s_firebolt":"fire_bolt", "s_firewall":"fire_wall", "s_flare":"fire_burst", "s_armageddon":"meteor_shower",
    "b_rend":"bloody_slash", "b_bleed":"bleed_axe", "b_massacre":"execution_axe", "b_quake":"earth_crack", "b_rupture":"earth_fissure",
    "b_thunder":"thunder_axe", "b_stormcry":"storm_horn", "b_godstorm":"godstorm",
    "n_spirit":"bone_spirit", "n_prison":"bone_cage", "n_bonestorm":"bone_vortex", "n_dagger":"poison_orb", "n_plague":"plague_cloud",
    "n_venom":"venom_skull", "n_drain":"soul_siphon", "n_deathwave":"death_wave",
    "r_coldarrow":"ice_arrow", "r_frostrain":"frost_arrow_rain", "r_freezeshot":"triple_ice_arrow", "r_glacier":"glacier_arrow",
    "r_firerain":"fire_arrow_rain", "r_phoenix":"phoenix_arrow", "r_inferno":"inferno_rain", "r_shockarrow":"shock_arrow",
    "r_javelin":"lightning_javelin", "r_stormrain":"storm_arrow_rain",
    "gu_incend":"incendiary_round", "gu_napalm":"napalm_bomb", "gu_airstrike":"airstrike", "gu_shock":"shock_round",
    "gu_railgun":"railgun", "gu_frost":"frost_round", "gu_cryo":"cryo_grenade", "gu_zero":"absolute_zero",
    "sk_arrows":"arrow_fan", "sk_multi":"triple_arrow", "sk_skullx":"skull", "sk_bow":"bow", "sk_down":"falling_arrow",
    "sk_axes":"crossed_axes", "sk_claw":"claw", "sk_chev":"charge_chevrons", "sk_drip":"blood_drop", "sk_hand":"spirit_hand",
    "sk_flame":"flame", "sk_bolt2":"blue_lightning", "warp":"rift_portal", "g_meteor":"meteor_shower", "g_chain":"chain_lightning",
    "g_nova":"frost_burst", "g_cry":"war_horn", "raise":"summon_skull", "chainlight":"chain_lightning", "frostnova":"frost_burst",
    "firearrow":"fire_arrow", "bonespear":"bone_spear", "poisonnova":"poison_burst", "rainarrow":"arrow_rain", "multishot":"arrow_fan",
    "snipe":"piercing_arrow", "meteor":"meteor", "blizzard":"blizzard", "thunder":"thunderstorm", "plague":"plague_cloud",
    "tele":"rift_portal", "leap":"leap_boot", "whirlwind":"spin_blade", "shout":"horn_wave", "zeal":"winged_blade",
    "corpse":"summon_skull", "bonearmor":"bone_shield",
}

INK = (20, 15, 22, 255)
PALETTES = {
    "holy": ((255, 246, 196, 255), (251, 203, 91, 255), (178, 102, 39, 255), (255, 255, 235, 255)),
    "steel": ((246, 240, 218, 255), (178, 188, 202, 255), (89, 101, 126, 255), (255, 234, 151, 255)),
    "sorcery": ((240, 231, 255, 255), (168, 123, 235, 255), (87, 67, 167, 255), (255, 252, 255, 255)),
    "barbarian": ((255, 218, 154, 255), (214, 100, 68, 255), (126, 48, 51, 255), (255, 241, 194, 255)),
    "necro": ((225, 219, 246, 255), (148, 116, 190, 255), (66, 49, 91, 255), (199, 255, 185, 255)),
    "ranger": ((232, 251, 177, 255), (129, 190, 104, 255), (56, 115, 78, 255), (255, 239, 184, 255)),
    "gunner": ((255, 232, 160, 255), (207, 154, 80, 255), (97, 90, 94, 255), (255, 248, 215, 255)),
    "ice": ((235, 255, 255, 255), (131, 218, 245, 255), (71, 126, 188, 255), (255, 255, 255, 255)),
    "fire": ((255, 247, 184, 255), (255, 133, 58, 255), (170, 48, 51, 255), (255, 255, 225, 255)),
    "lightning": ((255, 255, 192, 255), (123, 218, 255, 255), (72, 95, 190, 255), (255, 255, 255, 255)),
    "poison": ((236, 255, 172, 255), (136, 208, 71, 255), (57, 112, 66, 255), (255, 255, 210, 255)),
    "blood": ((255, 207, 178, 255), (219, 70, 79, 255), (115, 31, 52, 255), (255, 241, 203, 255)),
    "arcane": ((243, 222, 255, 255), (177, 119, 224, 255), (85, 57, 133, 255), (255, 247, 255, 255)),
}


def read_skill_ids(app: str) -> list[str]:
    old_match = re.search(r"const SKILL_ICON_NAMES=(\[.*?\]);const SKILL_ICON_INDEX", app)
    old = json.loads(old_match.group(1)) if old_match else []
    ids = set(old)
    # Base castable skills.
    a = app.index("const defs={")
    b = app.index("const CLASSES=", a)
    ids.update(re.findall(r"\b([A-Za-z_]\w*):\{key:", app[a:b]))
    # Every job-specific active skill.
    ids.update(re.findall(r"^\s*([A-Za-z_]\w*):E\(\{", app, re.M))
    ids.update(re.findall(r"defs\.([A-Za-z_]\w*)=G\(\{", app))
    # Every active and passive talent node.
    t = app.index("const TREE=")
    e = app.find(";const ", t)
    ids.update(re.findall(r"id:'([^']+)'", app[t:e]))
    ids.update(ALIASES)

    class_groups = [
        BASE[:9], ["cleave", "quake", "charge", "fist", "warcry", "whirl", "bash"],
        [k for k in ids if k.startswith("h_")], [k for k in ids if k.startswith("k_")],
        [k for k in ids if k.startswith("s_")], [k for k in ids if k.startswith("b_")],
        [k for k in ids if k.startswith("n_")], [k for k in ids if k.startswith("r_")],
        [k for k in ids if k.startswith("gu_")],
    ]
    ordered: list[str] = []
    for group in class_groups:
        for name in group:
            if name in ids and name not in ordered:
                ordered.append(name)
    for name in old + ALIASES + sorted(ids):
        if name in ids and name not in ordered:
            ordered.append(name)
    return ordered


def colors(name: str):
    if name.startswith("s_"):
        if any(w in name for w in ("glacial", "orb", "frost")): return PALETTES["ice"]
        if any(w in name for w in ("fire", "flare", "armageddon")): return PALETTES["fire"]
        return PALETTES["lightning"]
    if name.startswith("h_"): return PALETTES["holy"] if not any(w in name for w in ("ember", "pyre", "pillar")) else PALETTES["fire"]
    if name.startswith("k_"): return PALETTES["steel"] if not any(w in name for w in ("flame", "inferno", "brand")) else PALETTES["fire"]
    if name.startswith("b_"): return PALETTES["blood"] if name not in ("b_quake", "b_rupture") else PALETTES["barbarian"]
    if name.startswith("n_"): return PALETTES["poison"] if any(w in name for w in ("dagger", "plague", "venom")) else PALETTES["necro"]
    if name.startswith("r_"):
        if any(w in name for w in ("cold", "frost", "glacier")): return PALETTES["ice"]
        if any(w in name for w in ("fire", "inferno", "phoenix")): return PALETTES["fire"]
        if any(w in name for w in ("shock", "storm", "javelin")): return PALETTES["lightning"]
        return PALETTES["ranger"]
    if name.startswith("gu_"):
        if any(w in name for w in ("frost", "cryo", "zero")): return PALETTES["ice"]
        if any(w in name for w in ("incend", "napalm", "airstrike")): return PALETTES["fire"]
        if any(w in name for w in ("shock", "railgun")): return PALETTES["lightning"]
        return PALETTES["gunner"]
    if name.startswith("k_") or name in ("cleave", "quake", "charge", "fist", "bash", "whirl"): return PALETTES["steel"]
    if name.startswith("g_") or name in ("warp", "tele"): return PALETTES["arcane"]
    if name.startswith("sk_") or name in ("snipe", "multishot", "rainarrow", "firearrow"): return PALETTES["ranger"]
    if any(w in name for w in ("fire", "flame", "meteor", "ember", "pyre")): return PALETTES["fire"]
    if any(w in name for w in ("ice", "frost", "blizzard")): return PALETTES["ice"]
    if any(w in name for w in ("poison", "plague", "venom")): return PALETTES["poison"]
    if any(w in name for w in ("bone", "skull", "corpse", "raise")): return PALETTES["necro"]
    return PALETTES["holy"]


def stroke(d, points, color, width=2):
    d.line(points, fill=INK, width=width + 2, joint="curve")
    d.line(points, fill=color, width=width, joint="curve")


def draw_art(d, motif, hi, mid, low, shine):
    if motif == "bolt_rain":
        for x,y in ((7,8),(15,5),(23,8)):
            pts=[(x+2,y),(x-1,y+7),(x+2,y+7),(x,y+15),(x+6,y+6),(x+3,y+6)]
            d.polygon(pts,fill=mid,outline=INK);d.line([(x+2,y+1),(x+1,y+5)],fill=shine,width=1)
        d.rectangle((5,25,27,27),fill=low)
    elif motif in ("lightning", "blue_lightning", "chain_lightning", "holy_storm", "godstorm", "thunderstorm"):
        pts = [(19,4),(10,15),(16,15),(11,28),(23,13),(17,13)]
        d.polygon([(x+1,y+1) for x,y in pts], fill=INK); d.polygon(pts, fill=mid, outline=INK); stroke(d,[(19,5),(15,13)],shine,1)
        if motif in ("chain_lightning", "holy_storm", "godstorm", "thunderstorm"):
            stroke(d,[(7,8),(10,11),(8,14)],hi,1); stroke(d,[(24,17),(27,19),(25,23)],hi,1)
    elif motif in ("burst", "fire_burst", "cataclysm", "poison_burst", "frost_burst", "lightning_ring"):
        c = mid
        d.ellipse((7,7,25,25), fill=low, outline=INK, width=2)
        d.ellipse((10,10,22,22), fill=c, outline=hi, width=1)
        d.polygon([(16,8),(19,14),(25,16),(19,18),(16,24),(13,18),(7,16),(13,14)], fill=shine, outline=INK)
        for x,y in ((5,7),(26,7),(5,25),(26,25),(16,3),(16,28)): d.rectangle((x,y,x+1,y+1),fill=hi)
    elif motif == "flame_ring":
        d.ellipse((6,7,26,25),outline=INK,width=6);d.ellipse((7,8,25,24),outline=mid,width=3);d.ellipse((11,12,21,20),outline=shine,width=2)
        for x,y in ((8,7),(14,4),(21,6),(25,13),(23,22),(11,25)):
            d.polygon([(x,y+4),(x-2,y),(x+1,y-3),(x+3,y+1)],fill=mid,outline=INK)
            d.point((x+1,y),fill=shine)
    elif motif in ("cross", "star_cross", "holy_brand", "purge_flame"):
        d.rectangle((12,5,20,27),fill=INK);d.rectangle((5,12,27,20),fill=INK)
        d.rectangle((14,7,18,25),fill=mid);d.rectangle((7,14,25,18),fill=hi)
        d.rectangle((15,8,16,12),fill=shine)
        if motif != "cross": d.polygon([(16,3),(18,10),(25,11),(20,16),(23,23),(16,20),(9,24),(12,16),(7,11),(14,10)],outline=shine)
    elif motif in ("radiant_spear", "ice_spear", "lightning_javelin", "bone_spear", "piercing_arrow", "falling_arrow"):
        stroke(d,[(10,25),(22,7)],hi,3)
        d.polygon([(23,4),(25,13),(18,10)],fill=shine,outline=INK)
        d.line([(11,23),(13,25)],fill=low,width=3)
        if motif == "radiant_spear":
            d.rectangle((7,7,9,9),fill=shine);d.rectangle((25,18,27,20),fill=shine)
        if motif == "bone_spear": d.line([(13,22),(15,23),(14,25)],fill=low,width=2)
    elif motif in ("fire_orb", "frost_orb", "charged_orb", "poison_orb"):
        d.ellipse((6,6,26,26),fill=INK);d.ellipse((8,7,24,24),fill=low);d.ellipse((10,9,22,22),fill=mid)
        d.polygon([(16,10),(20,14),(19,19),(16,22),(12,18),(13,14)],fill=hi)
        d.rectangle((11,9,14,11),fill=shine)
        if motif in ("charged_orb", "frost_orb"): d.line([(6,16),(10,13)],fill=shine,width=1);d.line([(22,18),(26,15)],fill=shine,width=1)
    elif motif in ("shield", "shield_burst", "iron_shield", "tower_shield", "heart_shield", "bone_shield"):
        pts=[(16,4),(26,8),(25,18),(21,24),(16,28),(11,24),(7,18),(6,8)]
        d.polygon(pts,fill=INK);d.polygon([(16,7),(23,10),(22,18),(16,24),(10,18),(9,10)],fill=mid,outline=hi)
        d.line([(16,9),(16,22)],fill=low,width=2);d.line([(10,11),(16,9),(22,11)],fill=shine,width=1)
        if motif in ("shield_burst", "tower_shield"): d.line([(4,24),(9,21),(12,24),(15,21),(18,24),(22,21),(28,24)],fill=hi,width=1)
        if motif == "heart_shield": d.polygon([(16,18),(11,14),(12,12),(15,13),(16,15),(18,12),(21,13),(21,15)],fill=shine)
    elif motif in ("sword", "sword_slash", "winged_blade", "flame_sword", "inferno_sword", "crossed_daggers", "bloody_slash"):
        stroke(d,[(9,24),(22,7)],hi,3);d.polygon([(21,5),(26,6),(23,14),(20,13)],fill=shine,outline=INK)
        stroke(d,[(8,22),(13,26)],low,2)
        if motif in ("sword_slash", "bloody_slash", "flame_sword", "inferno_sword"):
            d.line([(6,25),(13,18)],fill=shine,width=1);d.point((7,23),fill=mid)
        if motif in ("crossed_daggers", "winged_blade"):
            stroke(d,[(22,24),(10,9)],mid,2)
        if motif in ("flame_sword", "inferno_sword"):
            d.polygon([(22,5),(24,2),(25,6),(28,4),(26,10)],fill=mid,outline=INK)
        if motif == "winged_blade": d.polygon([(8,12),(3,7),(11,9),(13,13)],fill=mid,outline=INK)
    elif motif in ("axe", "bleed_axe", "execution_axe", "thunder_axe", "crossed_axes"):
        stroke(d,[(11,26),(21,8)],hi,3)
        d.polygon([(20,6),(27,5),(27,12),(24,17),(19,14)],fill=INK)
        d.polygon([(21,7),(25,7),(25,12),(23,14),(20,12)],fill=mid,outline=shine)
        if motif in ("bleed_axe", "execution_axe"): d.rectangle((24,17,27,20),fill=(219,61,72,255))
        if motif == "crossed_axes": stroke(d,[(10,8),(23,25)],hi,2)
        if motif == "thunder_axe": d.line([(24,5),(21,10),(25,10),(22,15)],fill=shine,width=2)
    elif motif in ("hammer_slam", "holy_hammer"):
        stroke(d,[(12,26),(20,10)],low,3);d.rectangle((7,5,25,14),fill=INK);d.rectangle((9,6,23,12),fill=mid)
        d.rectangle((10,6,17,8),fill=hi);d.rectangle((13,14,19,16),fill=shine)
        if motif=="hammer_slam":d.line([(4,23),(9,20),(12,24),(16,21),(20,24),(27,20)],fill=hi,width=2)
    elif motif in ("earth_crack", "earth_fissure", "death_wave"):
        d.polygon([(3,19),(9,17),(12,20),(16,13),(20,19),(24,16),(29,19),(29,25),(3,25)],fill=low,outline=INK)
        d.line([(16,8),(13,14),(17,17),(14,21)],fill=shine,width=2)
        if motif=="death_wave":d.arc((5,8,27,24),190,350,fill=hi,width=2);d.arc((8,11,24,23),190,350,fill=mid,width=2)
        else:d.line([(5,26),(11,23),(14,27),(19,22),(24,26),(28,23)],fill=hi,width=1)
    elif motif in ("fire_wall", "fire_pillar", "fire_arrow_rain", "fire_arrow", "ember", "flame", "fire_bolt", "inferno_rain", "meteor", "meteor_shower", "absolute_zero", "incendiary_round", "napalm_bomb", "airstrike", "cryo_grenade"):
        if motif in ("fire_wall", "inferno_rain"):
            for x,h in ((7,11),(12,18),(17,13),(22,20),(27,12)):
                d.polygon([(x-3,27),(x-2,27-h+4),(x,27-h),(x+1,27-h+5),(x+3,27-h+8),(x+3,27)],fill=mid,outline=INK)
                d.line([(x,25),(x,27-h+5)],fill=shine,width=1)
        elif motif in ("meteor", "meteor_shower", "airstrike", "napalm_bomb", "cryo_grenade", "absolute_zero"):
            d.polygon([(7,9),(10,6),(22,18),(20,22)],fill=mid,outline=INK);d.polygon([(7,9),(4,5),(11,7)],fill=shine,outline=INK)
            d.line([(6,13),(3,18),(8,16)],fill=hi,width=2);d.line([(10,18),(7,23),(12,21)],fill=low,width=2)
            if motif in ("airstrike", "meteor_shower"): d.polygon([(20,7),(23,9),(23,15),(20,17)],fill=hi,outline=INK)
            if motif=="absolute_zero":d.polygon([(16,6),(18,13),(25,14),(19,18),(21,25),(16,20),(10,24),(13,17),(8,13),(15,12)],fill=shine,outline=INK)
        else:
            flame=[(16,4),(20,10),(19,14),(24,12),(25,19),(21,26),(16,28),(10,25),(7,19),(11,14),(13,18),(13,12)]
            d.polygon(flame,fill=INK);d.polygon([(x,y-1) for x,y in flame],fill=mid)
            d.polygon([(16,14),(20,20),(16,25),(12,21)],fill=hi);d.point((16,20),fill=shine)
    elif motif == "rage_flame":
        flame=[(16,4),(20,9),(19,14),(25,12),(26,19),(21,27),(15,28),(9,25),(6,19),(11,15),(12,10)]
        d.polygon(flame,fill=INK);d.polygon([(x,y-1) for x,y in flame],fill=low)
        d.polygon([(16,13),(21,18),(18,24),(12,21)],fill=mid);d.line([(13,19),(19,17)],fill=shine,width=2)
        d.point((8,11),fill=hi);d.point((25,8),fill=hi)
    elif motif in ("arrow_fan", "triple_arrow", "triple_ice_arrow", "arrow_rain", "frost_arrow_rain", "fire_arrow_rain", "storm_arrow_rain", "shock_arrow", "ice_arrow", "glacier_arrow", "phoenix_arrow", "piercing_arrow"):
        count=3 if "rain" in motif or motif in ("arrow_fan","triple_arrow","triple_ice_arrow") else 1
        for j in range(count):
            y=8+j*7 if count==3 else 15
            stroke(d,[(7,y+9),(23,y-7)],hi if j==1 else mid,2)
            d.polygon([(24,y-9),(26,y-3),(20,y-5)],fill=shine,outline=INK)
        if "ice" in motif or "frost" in motif or "glacier" in motif:
            d.point((8,7),fill=shine);d.point((26,22),fill=shine)
        if "phoenix" in motif:d.polygon([(8,10),(4,7),(7,13),(4,18),(11,15)],fill=low,outline=hi)
    elif motif in ("bow", "bowstring"):
        d.arc((6,5,26,27),285,75,fill=INK,width=4);d.arc((7,6,25,26),285,75,fill=hi,width=2);d.line([(9,7),(22,25)],fill=shine,width=1)
        stroke(d,[(9,23),(22,9)],mid,2)
    elif motif in ("skull", "summon_skull", "bone_spirit", "venom_skull"):
        d.ellipse((7,5,25,22),fill=INK);d.ellipse((9,6,23,20),fill=hi)
        d.rectangle((10,17,22,24),fill=mid,outline=INK);d.rectangle((11,11,15,15),fill=low);d.rectangle((18,11,22,15),fill=low)
        d.polygon([(15,16),(18,16),(16,19)],fill=INK)
        for x in (12,16,20):d.line([(x,21),(x,25)],fill=shine,width=1)
        if motif=="venom_skull":d.point((10,18),fill=(89,220,94,255));d.point((22,18),fill=(89,220,94,255))
    elif motif in ("bone_cage", "bone_shield"):
        d.polygon([(16,5),(26,10),(25,20),(16,27),(7,20),(6,10)],fill=low,outline=hi)
        for x in (10,14,18,22):d.line([(x,9),(x,22)],fill=shine,width=2)
        d.line([(8,14),(24,14)],fill=hi,width=2);d.line([(8,19),(24,19)],fill=hi,width=2)
    elif motif in ("bow", "blade"):
        stroke(d,[(8,24),(23,7)],hi,3)
    elif motif in ("poison_cloud", "plague_cloud", "blizzard"):
        d.ellipse((5,15,14,24),fill=low,outline=INK);d.ellipse((11,9,21,23),fill=mid,outline=INK);d.ellipse((18,14,28,24),fill=low,outline=INK)
        for x,y in ((10,12),(20,10),(25,17),(8,26),(23,27)):d.rectangle((x,y,x+1,y+1),fill=shine)
    elif motif in ("scales_eye", "eye"):
        d.polygon([(5,16),(11,10),(16,8),(21,10),(27,16),(21,22),(16,24),(11,22)],fill=mid,outline=INK)
        d.ellipse((12,11,20,21),fill=hi,outline=INK);d.ellipse((15,13,18,19),fill=low);d.point((16,14),fill=shine)
        stroke(d,[(8,6),(8,11)],shine,1);stroke(d,[(24,6),(24,11)],shine,1)
    elif motif in ("chain", "chain_lightning"):
        d.rounded_rectangle((4,9,17,18),radius=4,outline=INK,width=4);d.rounded_rectangle((15,14,28,23),radius=4,outline=INK,width=4)
        d.rounded_rectangle((5,9,17,18),radius=4,outline=hi,width=2);d.rounded_rectangle((15,14,27,23),radius=4,outline=mid,width=2)
        if motif=="chain_lightning":d.line([(10,6),(14,10),(12,13),(19,16),(17,20),(24,25)],fill=shine,width=2)
    elif motif in ("bomb", "bullet", "railgun", "incendiary_round", "shock_round", "frost_round"):
        d.ellipse((8,8,24,24),fill=INK);d.ellipse((10,9,22,22),fill=mid,outline=hi)
        d.rectangle((14,5,18,10),fill=shine,outline=INK);d.rectangle((12,14,18,16),fill=hi)
        if motif=="railgun":stroke(d,[(4,27),(27,4)],shine,2)
        else:d.point((23,8),fill=shine)
    elif motif in ("soul_siphon", "spirit_hand", "meditation"):
        d.arc((6,5,26,27),210,330,fill=hi,width=2);d.ellipse((12,10,20,18),fill=mid,outline=shine)
        for x,y in ((9,18),(12,22),(16,24),(20,22),(23,18)):d.point((x,y),fill=hi)
        if motif=="soul_siphon":d.line([(8,8),(13,12),(10,15)],fill=shine,width=2);d.line([(24,24),(20,20),(23,17)],fill=shine,width=2)
    elif motif in ("horn_wave", "storm_horn", "war_horn"):
        d.polygon([(6,12),(16,12),(25,6),(25,26),(16,20),(6,20)],fill=mid,outline=INK)
        d.rectangle((7,14,12,18),fill=hi);d.line([(16,12),(16,20)],fill=shine,width=2)
        for y in (8,13,19,24):d.line([(27,y),(30,y-2)],fill=hi,width=1)
    elif motif in ("spin_blade", "bone_vortex"):
        d.arc((6,6,27,27),205,65,fill=hi,width=3);d.arc((10,10,23,23),20,220,fill=mid,width=2)
        d.polygon([(24,5),(29,7),(24,11)],fill=shine);d.polygon([(8,22),(4,25),(10,27)],fill=low)
        d.line([(12,21),(21,10)],fill=hi,width=2)
    elif motif in ("heart", "heart_shield"):
        d.polygon([(16,26),(5,15),(6,9),(11,7),(16,12),(21,7),(26,9),(27,15)],fill=INK)
        d.polygon([(16,23),(8,15),(8,10),(12,9),(16,14),(20,9),(24,10),(24,15)],fill=mid)
        d.point((11,11),fill=shine);d.point((21,11),fill=hi)
    elif motif in ("winged_blade", "halo_wings", "heaven_wings", "phoenix"):
        d.polygon([(16,25),(12,17),(5,20),(7,14),(3,10),(11,11),(15,15)],fill=mid,outline=INK)
        d.polygon([(16,25),(20,17),(27,20),(25,14),(29,10),(21,11),(17,15)],fill=hi,outline=INK)
        d.ellipse((13,8,19,15),fill=shine,outline=INK)
        if motif=="phoenix":d.polygon([(16,6),(20,12),(16,10),(12,12)],fill=low,outline=shine)
    elif motif in ("sunburst", "radiance"):
        d.ellipse((10,10,22,22),fill=hi,outline=INK)
        for i in range(8):
            a=i*math.pi/4; x=16+round(math.cos(a)*11);y=16+round(math.sin(a)*11)
            d.line([(16+round(math.cos(a)*7),16+round(math.sin(a)*7)),(x,y)],fill=shine,width=2)
        d.point((14,13),fill=shine)
    elif motif in ("gauntlet", "hand"):
        d.polygon([(8,23),(9,15),(12,12),(14,17),(15,7),(18,6),(19,15),(21,8),(24,9),(23,17),(26,13),(28,15),(24,23),(18,27),(11,26)],fill=mid,outline=INK)
        d.line([(11,22),(19,24),(24,20)],fill=hi,width=2)
    elif motif in ("claw", "claw_slash"):
        for i in range(3):
            x=8+i*7;d.polygon([(x,25),(x+3,14),(x+2,6),(x+6,11),(x+5,17),(x+2,26)],fill=mid,outline=INK)
            d.line([(x+2,22),(x+4,14)],fill=shine,width=1)
    elif motif in ("blood_drop", "bleed"):
        d.polygon([(16,4),(23,13),(25,19),(22,25),(16,28),(10,25),(7,19),(9,13)],fill=INK)
        d.polygon([(16,6),(21,14),(23,19),(20,24),(16,26),(11,23),(9,19),(11,14)],fill=mid)
        d.line([(14,12),(12,17)],fill=shine,width=2)
    elif motif in ("rift_portal",):
        d.ellipse((6,4,26,28),fill=INK);d.ellipse((9,6,23,26),fill=low,outline=hi,width=2)
        d.ellipse((12,9,20,23),fill=mid);d.line([(14,10),(18,13),(14,17),(19,21)],fill=shine,width=2)
    elif motif in ("dash_arrow", "charge_chevrons", "leap_boot"):
        if motif=="leap_boot":
            d.polygon([(8,9),(15,9),(16,17),(25,19),(24,24),(12,24),(10,19)],fill=mid,outline=INK)
            d.line([(12,11),(14,17),(20,19)],fill=shine,width=2)
        else:
            for x in (7,13,19):d.polygon([(x,10),(x+6,16),(x,22)],fill=hi if x==13 else mid,outline=INK)
            d.line([(5,25),(25,25)],fill=shine,width=1)
    else:
        # Clear, unique class-colored rune for any future skill id.
        seed=sum((i+1)*ord(c) for i,c in enumerate(motif))
        d.ellipse((6,6,26,26),fill=low,outline=hi,width=2)
        for i in range(3):
            x=9+(seed>>(i*3))%13; y=9+(seed>>(i*5+2))%13
            d.rectangle((x,y,x+3,y+3),fill=(hi,mid,shine)[i])
        d.line([(8,24),(24,8)],fill=shine,width=1)


def theme(name: str):
    if name.startswith("s_") and any(x in name for x in ("glacial","orb","frost")): return "ice"
    if name.startswith("s_") and any(x in name for x in ("fire","flare","armageddon")): return "fire"
    if name.startswith("h_"): return "holy"
    if name.startswith("k_"): return "steel"
    if name.startswith("b_"): return "barbarian"
    if name.startswith("n_"): return "necro"
    if name.startswith("r_"):
        return "ice" if any(x in name for x in ("cold","frost","glacier")) else "fire" if any(x in name for x in ("fire","inferno","phoenix")) else "lightning" if any(x in name for x in ("shock","storm","javelin")) else "ranger"
    if name.startswith("gu_"):
        return "ice" if any(x in name for x in ("frost","cryo","zero")) else "fire" if any(x in name for x in ("incend","napalm","airstrike")) else "lightning" if any(x in name for x in ("shock","railgun")) else "gunner"
    return "arcane" if name.startswith("g_") or name in ("warp","tele") else "holy"


def draw_icon(name: str, index: int) -> Image.Image:
    c = PALETTES[theme(name)]
    hi, mid, low, shine = c
    im=Image.new("RGBA",(32,32),(0,0,0,0));d=ImageDraw.Draw(im)
    # Full-bleed beveled square, not a tiny emblem floating inside a button.
    d.rectangle((0,0,31,31),fill=INK)
    d.rectangle((1,1,30,30),fill=(30,23,31,255),outline=low)
    d.line([(3,3),(11,3)],fill=hi,width=1);d.line([(20,28),(28,28)],fill=low,width=1)
    d.point((2,2),fill=shine);d.point((29,29),fill=mid)
    # Elemental corner shards subtly differentiate each skill, without covering its silhouette.
    d.rectangle((3+(index%4),26,5+(index%4),27),fill=low)
    draw_art(d,MOTIF.get(name,"sigil"),hi,mid,low,shine)
    return im.resize((CELL,CELL),Image.Resampling.NEAREST)


def main():
    app=APP.read_text(encoding="utf-8")
    names=read_skill_ids(app)
    cols=COLS;rows=math.ceil(len(names)/cols)
    sheet=Image.new("RGBA",(cols*CELL,rows*CELL),(0,0,0,0))
    for i,name in enumerate(names): sheet.alpha_composite(draw_icon(name,i),((i%cols)*CELL,(i//cols)*CELL))
    OUT.mkdir(parents=True,exist_ok=True)
    sheet.save(OUT/"skill_icons.png",optimize=True)
    (OUT/"skill_icons.json").write_text(json.dumps({"cell":CELL,"columns":cols,"rows":rows,"icons":names},ensure_ascii=False,indent=2),encoding="utf-8")
    map_js="const SKILL_ICON_NAMES="+json.dumps(names,ensure_ascii=False)+";const SKILL_ICON_INDEX=Object.fromEntries(SKILL_ICON_NAMES.map((n,i)=>[n,i]));const SKILL_IMG=Object.assign(new Image(),{src:'assets/ui/skill_icons.png'});"
    app=re.sub(r"const SKILL_ICON_NAMES=\[.*?\];const SKILL_ICON_INDEX=Object\.fromEntries\(SKILL_ICON_NAMES\.map\(\(n,i\)=>\[n,i\]\)\);const SKILL_IMG=Object\.assign\(new Image\(\),\{src:'assets/ui/skill_icons\.png'\}\);",map_js,app,count=1)
    APP.write_text(app,encoding="utf-8")
    print(f"Rebuilt {len(names)} class/talent icons: {cols}x{rows}, {sheet.width}x{sheet.height}px")


if __name__=="__main__": main()
