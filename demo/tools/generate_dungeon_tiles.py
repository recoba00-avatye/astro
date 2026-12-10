from pathlib import Path
from PIL import Image, ImageDraw
import random

ROOT = Path(__file__).resolve().parents[1] / 'assets'
ATLAS = ROOT / 'dungeon_floor_atlas.png'


def main():
    sheet = Image.new('RGBA', (256, 128), (0, 0, 0, 0))
    for cell in range(32):
        rng = random.Random(7801 + cell * 19)
        ox, oy = cell % 8 * 32, cell // 8 * 32
        tile = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        draw = ImageDraw.Draw(tile)
        base = rng.choice([(47,45,52),(52,49,55),(43,45,51),(57,52,56),(48,50,54)])
        draw.rectangle((0,0,31,31), fill=(22,21,26,255))
        draw.rectangle((1,1,30,30), fill=(*base,255))
        hi = tuple(min(255, c+13) for c in base)
        lo = tuple(max(0, c-12) for c in base)
        draw.line((2,2,29,2,29,3), fill=(*hi,255))
        draw.line((2,2,2,29), fill=(*hi,190))
        draw.line((3,29,29,29,29,3), fill=(*lo,255))
        for _ in range(rng.randint(5,10)):
            x, y = rng.randint(5,27), rng.randint(5,27)
            color = rng.choice([(90,82,75,100),(111,91,62,95),(95,104,102,80),(28,27,32,150)])
            if rng.random() < .65:
                draw.point((x,y), fill=color)
            else:
                draw.line((x,y,x+rng.choice([-2,-1,1,2]),y), fill=color)
        if cell in (3,8,14,21,27):
            path = [(rng.randint(7,12),rng.randint(5,10)),(rng.randint(12,18),rng.randint(11,15)),(rng.randint(10,15),rng.randint(17,22)),(rng.randint(16,24),rng.randint(22,27))]
            draw.line(path, fill=(25,23,27,255), width=2)
            draw.line(path, fill=(91,75,61,160))
        if cell in (6,17,25):
            x, y = rng.randint(5,22), rng.randint(5,22)
            draw.point((x,y),fill=(116,132,101,190)); draw.point((x+1,y),fill=(76,101,72,220)); draw.point((x,y+1),fill=(74,96,69,210))
        if cell in (11,23):
            draw.line((13,8,17,12,13,16), fill=(124,92,56,150))
            draw.point((15,12), fill=(183,139,74,180))
        sheet.alpha_composite(tile, (ox, oy))
    ATLAS.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(ATLAS)


if __name__ == '__main__':
    main()
