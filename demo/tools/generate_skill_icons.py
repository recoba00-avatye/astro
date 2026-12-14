"""Create the original transparent pixel skill icon atlas used by the PWA.

Each icon is authored at 32x32 and enlarged with nearest-neighbor sampling.
Output: demo/assets/ui/skill_icons.png (8 columns x 10 rows, 64px cells).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "ui"
CELL = 64
COLS = 8
NAMES = [
    "bolt", "nova", "heal", "smite", "fireball", "ward", "chain", "judgment",
    "bless", "cleave", "quake", "charge", "fist", "warcry", "whirl", "bash",
    "h_zeal", "h_judg", "h_ember", "h_pyre", "h_med", "h_faith", "h_grace",
    "k_blade", "k_crit", "k_rage", "k_slam", "k_iron", "k_vigor", "k_bulwark",
    "sk_arrows", "sk_multi", "sk_skullx", "sk_bow", "sk_down", "sk_axes",
    "sk_claw", "sk_chev", "sk_drip", "sk_hand", "sk_flame", "sk_bolt2",
    "warp", "g_meteor", "g_chain", "g_nova", "g_cry", "raise", "chainlight",
    "frostnova", "firearrow", "bonespear", "poisonnova", "rainarrow", "multishot",
    "snipe", "meteor", "blizzard", "thunder", "plague", "tele", "leap",
    "whirlwind", "shout", "zeal", "corpse", "bonearmor",
]

INK = (24, 17, 25, 255)
FRAME = (56, 43, 59, 255)
PALETTES = {
    "holy": ((255, 229, 139, 255), (246, 188, 71, 255), (139, 81, 37, 255), (255, 247, 204, 255)),
    "fire": ((255, 225, 120, 255), (244, 111, 47, 255), (151, 43, 53, 255), (255, 247, 198, 255)),
    "ice": ((218, 249, 255, 255), (111, 204, 233, 255), (63, 101, 169, 255), (255, 255, 255, 255)),
    "lightning": ((255, 250, 174, 255), (117, 203, 255, 255), (68, 89, 181, 255), (255, 255, 240, 255)),
    "nature": ((207, 251, 151, 255), (112, 192, 100, 255), (51, 112, 79, 255), (255, 248, 203, 255)),
    "blood": ((255, 167, 142, 255), (209, 62, 70, 255), (110, 35, 64, 255), (255, 230, 184, 255)),
    "arcane": ((238, 206, 255, 255), (171, 110, 225, 255), (84, 57, 145, 255), (255, 242, 255, 255)),
    "steel": ((243, 239, 218, 255), (164, 173, 185, 255), (80, 88, 111, 255), (255, 246, 203, 255)),
}


def palette(name: str):
    if any(k in name for k in ("ice", "frost", "blizzard", "cold")):
        return PALETTES["ice"]
    if any(k in name for k in ("fire", "ember", "pyre", "meteor", "flame")):
        return PALETTES["fire"]
    if any(k in name for k in ("bolt", "thunder", "chain", "smite", "zeal")):
        return PALETTES["lightning"] if name.startswith("sk_") or "thunder" in name else PALETTES["holy"]
    if any(k in name for k in ("bone", "skull", "corpse", "raise", "plague")):
        return PALETTES["arcane"]
    if any(k in name for k in ("rage", "blood", "drip", "bash", "axe", "slam")):
        return PALETTES["blood"]
    if any(k in name for k in ("bow", "arrow", "hunt", "multi", "snipe")):
        return PALETTES["nature"]
    if any(k in name for k in ("heal", "bless", "faith", "med", "grace", "judg")):
        return PALETTES["holy"]
    if any(k in name for k in ("blade", "cleave", "fist", "iron", "bulwark", "whirl", "leap")):
        return PALETTES["steel"]
    return PALETTES["arcane"]


def line(draw, pts, color, width=2):
    draw.line(pts, fill=INK, width=width + 2, joint="curve")
    draw.line(pts, fill=color, width=width, joint="curve")


def draw_icon(name: str) -> Image.Image:
    hi, mid, low, glint = palette(name)
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Carved octagonal reliquary frame, shared by the skill family.
    outer = [(16, 1), (26, 6), (30, 16), (26, 26), (16, 31), (6, 26), (2, 16), (6, 6)]
    inner = [(16, 4), (24, 8), (27, 16), (24, 24), (16, 28), (8, 24), (5, 16), (8, 8)]
    d.polygon(outer, fill=INK)
    d.polygon(inner, fill=(35, 28, 42, 255), outline=FRAME)
    d.line([(8, 8), (16, 4), (24, 8)], fill=(92, 72, 70, 255), width=1)
    d.point((7, 16), fill=mid); d.point((24, 24), fill=low)

    if any(k in name for k in ("bolt", "smite", "thunder", "chainlight")):
        pts = [(18, 6), (11, 16), (16, 16), (12, 26), (22, 13), (17, 13)]
        d.polygon([(x + 1, y + 1) for x, y in pts], fill=INK)
        d.polygon(pts, fill=mid, outline=INK)
        d.line([(18, 7), (14, 14)], fill=hi, width=2)
        d.line([(15, 18), (13, 23)], fill=glint, width=1)
        if "chain" in name:
            d.ellipse((5, 11, 11, 17), outline=hi, width=2); d.ellipse((21, 15, 27, 21), outline=hi, width=2)
    elif any(k in name for k in ("heal", "bless", "med", "faith", "vigor", "grace")):
        d.rectangle((13, 8, 19, 24), fill=INK); d.rectangle((8, 13, 24, 19), fill=INK)
        d.rectangle((14, 8, 18, 23), fill=mid); d.rectangle((9, 14, 23, 18), fill=hi)
        d.line([(14, 9), (14, 13)], fill=glint, width=1)
        if "vigor" in name or "faith" in name:
            d.ellipse((12, 11, 20, 20), outline=hi, width=1)
    elif any(k in name for k in ("nova", "meteor", "pyre", "flame", "fire", "ember", "plague", "poison")):
        flame = [(16, 5), (20, 11), (19, 15), (24, 13), (25, 19), (22, 25), (16, 27), (10, 24), (8, 19), (11, 15), (13, 18), (13, 13)]
        d.polygon(flame, fill=INK)
        d.polygon([(x, y - 1) for x, y in flame], fill=low)
        inner_flame = [(16, 13), (19, 17), (20, 21), (16, 25), (12, 21), (14, 18)]
        d.polygon(inner_flame, fill=mid)
        d.polygon([(16, 17), (18, 20), (16, 23), (14, 20)], fill=hi)
        if "nova" in name:
            for x, y in ((16, 3), (27, 11), (28, 21), (5, 21), (5, 11)):
                d.rectangle((x, y, x + 1, y + 1), fill=glint)
    elif any(k in name for k in ("ward", "shield", "bulwark", "iron", "bonearmor")):
        sh = [(16, 5), (25, 8), (24, 18), (21, 23), (16, 27), (11, 23), (8, 18), (7, 8)]
        d.polygon(sh, fill=INK)
        d.polygon([(16, 7), (23, 9), (22, 18), (16, 24), (10, 18), (9, 9)], fill=mid)
        d.line([(10, 10), (16, 8), (22, 10)], fill=hi, width=2)
        d.line([(16, 10), (16, 22)], fill=low, width=2)
        d.polygon([(13, 15), (16, 12), (19, 15), (16, 19)], fill=glint)
    elif any(k in name for k in ("bow", "arrow", "multi", "rainarrow", "snipe")):
        line(d, [(9, 23), (22, 9)], hi, 2)
        d.polygon([(23, 7), (22, 13), (19, 10)], fill=glint, outline=INK)
        d.line([(7, 8), (11, 10), (15, 16), (16, 22)], fill=low, width=2)
        d.line([(8, 8), (21, 23)], fill=mid, width=1)
        if "multi" in name or "rain" in name:
            line(d, [(7, 17), (15, 17), (22, 24)], hi, 1)
            line(d, [(10, 7), (17, 12), (24, 12)], mid, 1)
        if "bow" in name:
            d.arc((7, 6, 24, 26), 285, 75, fill=glint, width=2)
    elif any(k in name for k in ("axe", "cleave", "blade", "sword", "zeal", "fist", "bash", "slam", "whirl", "leap", "charge")):
        if "fist" in name:
            d.rectangle((11, 14, 21, 22), fill=INK); d.rectangle((12, 13, 20, 20), fill=mid)
            for x in (12, 15, 18): d.rectangle((x, 9, x + 2, 15), fill=hi, outline=INK)
            d.polygon([(12, 20), (22, 18), (25, 22), (19, 25), (12, 24)], fill=low, outline=INK)
        elif "bash" in name or "slam" in name or "quake" in name:
            d.rectangle((14, 12, 18, 26), fill=low, outline=INK)
            d.rectangle((8, 7, 24, 14), fill=INK); d.rectangle((10, 8, 22, 13), fill=mid)
            d.rectangle((11, 8, 18, 10), fill=hi)
            d.line([(7, 24), (11, 21), (13, 25), (17, 22), (20, 25), (25, 22)], fill=glint, width=1)
        elif "axe" in name or "cleave" in name:
            d.line([(11, 24), (21, 9)], fill=hi, width=3)
            d.polygon([(19, 7), (27, 7), (26, 15), (22, 17), (18, 13)], fill=INK)
            d.polygon([(20, 8), (25, 8), (24, 14), (21, 15), (19, 12)], fill=mid)
            d.line([(9, 25), (13, 26)], fill=low, width=2)
        elif "whirl" in name:
            d.arc((8, 8, 24, 24), 205, 325, fill=hi, width=3); d.arc((10, 9, 27, 25), 20, 150, fill=mid, width=2)
            d.polygon([(22, 8), (27, 8), (24, 12)], fill=glint)
            d.line([(12, 22), (22, 11)], fill=low, width=2)
        else:
            d.polygon([(19, 5), (23, 7), (16, 20), (13, 24), (12, 18)], fill=INK)
            d.polygon([(19, 6), (22, 8), (16, 19), (14, 21), (14, 17)], fill=hi)
            d.line([(12, 20), (20, 26)], fill=mid, width=2); d.line([(15, 23), (18, 20)], fill=glint, width=1)
    elif any(k in name for k in ("skull", "corpse", "bonespear", "raise")):
        d.ellipse((9, 7, 23, 21), fill=INK); d.ellipse((11, 8, 21, 19), fill=hi)
        d.rectangle((12, 17, 20, 23), fill=mid, outline=INK)
        d.rectangle((13, 12, 15, 15), fill=low); d.rectangle((18, 12, 20, 15), fill=low)
        d.polygon([(15, 17), (18, 17), (16, 20)], fill=low)
        for x in (13, 16, 19): d.line([(x, 20), (x, 23)], fill=glint, width=1)
    elif "chain" in name:
        d.rounded_rectangle((7, 9, 18, 17), radius=3, outline=hi, width=3)
        d.rounded_rectangle((14, 15, 25, 23), radius=3, outline=mid, width=3)
        d.line([(13, 15), (19, 18)], fill=glint, width=1)
    elif any(k in name for k in ("hand", "shout", "cry", "warcry")):
        d.polygon([(10, 23), (12, 15), (14, 13), (16, 18), (18, 7), (21, 7), (21, 16), (24, 10), (26, 12), (23, 21), (18, 26)], fill=mid, outline=INK)
        d.line([(12, 22), (18, 24), (23, 20)], fill=hi, width=2)
        for y in (9, 13, 17): d.line([(25, y), (28, y - 2)], fill=glint, width=1)
    elif "tele" in name or "warp" in name:
        d.ellipse((7, 6, 25, 26), outline=hi, width=2); d.ellipse((11, 10, 21, 22), outline=mid, width=2)
        d.polygon([(16, 10), (21, 16), (16, 22), (11, 16)], fill=low, outline=glint)
        d.point((16, 16), fill=glint)
    else:
        # Arcane sigil fallback: unique rune based on the skill name.
        seed = sum((i + 1) * ord(c) for i, c in enumerate(name))
        d.ellipse((8, 7, 24, 25), outline=mid, width=2)
        d.line([(16, 8), (16, 24)], fill=hi, width=2)
        d.line([(10, 12 + seed % 4), (22, 19 - seed % 4)], fill=glint, width=2)
        d.rectangle((14 + seed % 5, 12, 17 + seed % 4, 15), fill=low)

    # Small, crisp specular pixels make the set legible at 24px UI size.
    d.point((8, 9), fill=hi)
    d.point((23, 22), fill=low)
    return im.resize((CELL, CELL), Image.Resampling.NEAREST)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = math.ceil(len(NAMES) / COLS)
    sheet = Image.new("RGBA", (COLS * CELL, rows * CELL), (0, 0, 0, 0))
    for idx, name in enumerate(NAMES):
        sheet.alpha_composite(draw_icon(name), ((idx % COLS) * CELL, (idx // COLS) * CELL))
    sheet.save(OUT / "skill_icons.png", optimize=True)
    (OUT / "skill_icons.json").write_text(json.dumps({"cell": CELL, "columns": COLS, "rows": rows, "icons": NAMES}, indent=2), encoding="utf-8")
    print(f"Wrote {OUT / 'skill_icons.png'}: {COLS}x{rows} icons ({len(NAMES)} skills)")


if __name__ == "__main__":
    main()
