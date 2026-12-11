"""Slice the 2x4 NPC portrait sheet into pixelated story portraits.

usage: python slice_npc_portraits.py [src.png] [out_dir] [preview.png]
Each portrait: square head-and-shoulders crop -> 64x64 with a 40-color palette,
saved at 64px (the game scales it up with image-rendering: pixelated).
"""
import sys
from pathlib import Path
from PIL import Image, ImageEnhance

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'npc_portraits_src.png'
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / 'assets' / 'npc_portraits'
PREVIEW = Path(sys.argv[3]) if len(sys.argv) > 3 else None
SIZE, COLORS = 64, 40
# name: (center x, top y, side) in source pixels (sheet is 1728x2304, cells 864x576)
CROPS = {
    'edric': (432, 40, 430),   # old wizard with staff
    'naru':  (1286, 30, 430),  # hooded rogue girl, coin
    'bryn':  (437, 600, 430),  # armored warrior woman
    'mira':  (1281, 600, 430), # druid girl, glowing sprout
    'gorn':  (448, 1172, 430), # blacksmith, hammer + potion
    'toby':  (1281, 1172, 430),# peasant boy
    'kasha': (360, 1745, 430), # shaman crone, bone charm
    'ian':   (1240, 1745, 430),# boy holding a flame
}

def main():
    img = Image.open(SRC).convert('RGB')
    OUT.mkdir(parents=True, exist_ok=True)
    tiles = []
    for name, (cx, top, side) in CROPS.items():
        box = (cx - side // 2, top, cx + side // 2, top + side)
        c = img.crop(box)
        c = ImageEnhance.Contrast(c).enhance(1.12)
        c = ImageEnhance.Color(c).enhance(1.08)
        small = c.resize((SIZE, SIZE), Image.LANCZOS)
        q = small.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
        q.save(OUT / f'{name}.png', optimize=True)
        tiles.append(q)
    if PREVIEW:
        sheet = Image.new('RGB', (SIZE * 4 * 3, SIZE * 2 * 3))
        for i, t in enumerate(tiles):
            sheet.paste(t.resize((SIZE * 3, SIZE * 3), Image.NEAREST), ((i % 4) * SIZE * 3, (i // 4) * SIZE * 3))
        sheet.save(PREVIEW)

if __name__ == '__main__':
    main()
