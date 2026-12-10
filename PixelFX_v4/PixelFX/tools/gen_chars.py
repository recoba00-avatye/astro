"""Built-in test characters (grid sprite sheets + character JSON) for the lab.

Characters live in lab/characters/<name>.png + <name>.json. The JSON format is the
same one the web lab exports, so the user's own characters drop in beside these.
"""
import os, json, math
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "lab", "characters")
FW = FH = 32

DUMMY = [
    ".....kkkkkk.....", "....kyyyyyyk....", "...kyyYYYYyyk...", "...kyYyyyyYyk...", "...kyyyyyyyyk...",
    "...kyykyykyyk...", "....kyyyyyyk....", ".....kkyykk.....", "..kkkkkyykkkkk..", ".kbbbbbbbbbbbbk.",
    "..kkkkkyykkkkk..", ".....kyyyyk.....", "....kyyyyyyk....", "....kyrrrryk....", "....kyyyyyyk....",
    "....kyyyyyyk....", ".....kyyyyk.....", "......kbbk......", "......kbbk......", "......kbbk......",
    "......kbbk......", "....kkkbbkkk....", "...kbbbbbbbbk...", "...kkkkkkkkkk...",
]
DC = {"k": (42, 30, 26), "y": (232, 195, 90), "Y": (246, 220, 134), "b": (138, 90, 52), "r": (200, 68, 58)}

SLIME = [
    "......kkkkkk......", "....kkggggggkk....", "...kggGGggggggk...", "..kgGWGgggggggggk.",
    ".kgGWWGggggggggggk", ".kgGGGgggkggkgggk.", "kggggggggkggkggggk", "kggggggggggggggggk",
    "kgggggggkkkkgggggk", "kggggggggggggggddk", ".kdggggggggggdddk.", "..kkddddddddddkk..",
    "....kkkkkkkkkk....",
]
SC = {"k": (24, 48, 40), "g": (98, 200, 90), "G": (170, 240, 140), "W": (240, 255, 230), "d": (52, 140, 70)}


def draw_map(rows, cols, ox=0, oy=0, flash=False, sx=1.0, sy=1.0, skew=0.0):
    img = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    h = len(rows); w = len(rows[0])
    px = img.load()
    base_x = (FW - w * sx) / 2 + ox
    base_y = FH - 1 - h * sy + oy
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            col = (255, 255, 255) if flash and ch != "k" else cols[ch]
            # scale around bottom centre, skew top rows sideways
            sk = skew * (h - r) / h
            for yy in range(int(round(r * sy)), max(int(round(r * sy)) + 1, int(round((r + 1) * sy)))):
                for xx in range(int(round(c * sx)), max(int(round(c * sx)) + 1, int(round((c + 1) * sx)))):
                    X = int(round(base_x + xx + sk)); Y = int(round(base_y + yy))
                    if 0 <= X < FW and 0 <= Y < FH:
                        px[X, Y] = col + (255,)
    return img


def rot(img, deg):
    r = img.rotate(-deg, resample=Image.NEAREST, center=(FW / 2, FH - 2))
    return r


def sheet(rows_of_frames):
    cols = max(len(r) for r in rows_of_frames)
    out = Image.new("RGBA", (cols * FW, len(rows_of_frames) * FH), (0, 0, 0, 0))
    for r, frames in enumerate(rows_of_frames):
        for c, fr in enumerate(frames):
            out.paste(fr, (c * FW, r * FH), fr)
    return out, cols


def build_dummy():
    idle = [draw_map(DUMMY, DC, skew=s) for s in (0, .6, 1, .6)]
    attack = [draw_map(DUMMY, DC, skew=s) for s in (-1, 1.5, 3, 1)]
    cast = [draw_map(DUMMY, DC, oy=o) for o in (0, -1, -2, -1)]
    hit = [draw_map(DUMMY, DC, flash=True, skew=-2), draw_map(DUMMY, DC, skew=-1.5), draw_map(DUMMY, DC, skew=-.5)]
    death = [rot(draw_map(DUMMY, DC), d) for d in (0, -20, -45, -70, -88)]
    walk = [draw_map(DUMMY, DC, oy=o) for o in (0, -1, 0, -1)]
    img, cols = sheet([idle, attack, cast, hit, death, walk])
    return img, {
        "name": "허수아비", "image": "dummy.png", "cols": cols, "rows": 6, "scale": 3, "pivot": [16, 31], "body": [14, 25], "face": 1,
        "anims": {
            "idle": {"row": 0, "start": 0, "count": 4, "fps": 5, "loop": True},
            "attack": {"row": 1, "start": 0, "count": 4, "fps": 12, "loop": False, "hit": 2},
            "cast": {"row": 2, "start": 0, "count": 4, "fps": 8, "loop": False, "hit": 2},
            "hit": {"row": 3, "start": 0, "count": 3, "fps": 12, "loop": False},
            "death": {"row": 4, "start": 0, "count": 5, "fps": 10, "loop": False},
            "walk": {"row": 5, "start": 0, "count": 4, "fps": 8, "loop": True},
        }}


def build_slime():
    idle = [draw_map(SLIME, SC, sx=a, sy=b) for a, b in ((1, 1), (1.06, .94), (1.1, .9), (1.04, .97))]
    attack = [draw_map(SLIME, SC, sx=.9, sy=1.15), draw_map(SLIME, SC, sx=1.2, sy=.85, ox=2), draw_map(SLIME, SC, sx=1.3, sy=.8, ox=4), draw_map(SLIME, SC, sx=1.05, sy=.95, ox=1)]
    cast = [draw_map(SLIME, SC, sx=a, sy=b) for a, b in ((.95, 1.05), (.9, 1.15), (.85, 1.25), (.95, 1.05))]
    hit = [draw_map(SLIME, SC, flash=True, sx=1.25, sy=.8), draw_map(SLIME, SC, sx=1.15, sy=.88), draw_map(SLIME, SC, sx=1.05, sy=.96)]
    death = [draw_map(SLIME, SC, sx=1 + i * .18, sy=max(.2, 1 - i * .2)) for i in range(5)]
    walk = [draw_map(SLIME, SC, sx=a, sy=b, oy=o) for a, b, o in ((1, 1, 0), (.92, 1.1, -2), (1, 1, -3), (1.1, .9, 0))]
    img, cols = sheet([idle, attack, cast, hit, death, walk])
    return img, {
        "name": "슬라임", "image": "slime.png", "cols": cols, "rows": 6, "scale": 3, "pivot": [16, 31], "body": [18, 13], "face": 1,
        "anims": {
            "idle": {"row": 0, "start": 0, "count": 4, "fps": 6, "loop": True},
            "attack": {"row": 1, "start": 0, "count": 4, "fps": 12, "loop": False, "hit": 2},
            "cast": {"row": 2, "start": 0, "count": 4, "fps": 8, "loop": False, "hit": 2},
            "hit": {"row": 3, "start": 0, "count": 3, "fps": 12, "loop": False},
            "death": {"row": 4, "start": 0, "count": 5, "fps": 10, "loop": False},
            "walk": {"row": 5, "start": 0, "count": 4, "fps": 8, "loop": True},
        }}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (("dummy", build_dummy), ("slime", build_slime)):
        img, js = fn()
        img.save(os.path.join(OUT, name + ".png"))
        json.dump(js, open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(name, img.size)
