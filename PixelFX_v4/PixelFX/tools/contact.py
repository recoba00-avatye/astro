"""Compact review: python tools/contact.py out.png name1 name2 ... (or --cat X [--from name])"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
import build
from pxcore import frames_to_sheet

def main():
    a = sys.argv[1:]
    out = a[0]; names = a[1:]
    E = build.load_all()
    if names and names[0] == "--cat":
        cat = names[1]; names = [k for k, m in E.items() if m["cat"] == cat]
        if "--from" in a:
            st = a[a.index("--from") + 1]; names = names[names.index(st):]
    K = 8; S = 2
    rows = []
    for nm in names:
        m = E[nm]; fr = m["fn"](); sh = frames_to_sheet(fr, m["variants"][0]); w, h = m["size"]
        idx = sorted(set(int(i * (len(fr) - 1) / (K - 1)) for i in range(K))) if len(fr) > K else list(range(len(fr)))
        rows.append((nm, sh, w, h, idx))
    sc = lambda w, h: S if max(w, h) <= 64 else 1
    W = 150 + max(len(i) * (w * sc(w, h) + 3) for _, _, w, h, i in rows)
    H = sum(h * sc(w, h) + 6 for _, _, w, h, _ in rows)
    img = Image.new("RGBA", (W, H), (30, 28, 48, 255)); d = ImageDraw.Draw(img); y = 0
    for nm, sh, w, h, idx in rows:
        s = sc(w, h)
        d.text((3, y + 2), nm, fill=(220, 220, 240, 255))
        for j, i in enumerate(idx):
            f = sh.crop((i * w, 0, (i + 1) * w, h)).resize((w * s, h * s), Image.NEAREST)
            bg = Image.new("RGBA", f.size, (16, 14, 30, 255)); bg.alpha_composite(f)
            img.paste(bg, (150 + j * (w * s + 3), y))
        y += h * s + 6
    img.save(out); print(out, img.size)

main()
