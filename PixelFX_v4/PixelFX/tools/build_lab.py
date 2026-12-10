"""web/lab.html — self-contained lab (double-click to open, also published as an artifact).

Sheets are shelf-packed into a few atlases so the page carries ~10 images instead of 650.
"""
import os, sys, json, base64, io, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "addons", "pixel_fx")
WEB = os.path.join(ROOT, "web")
LAB = os.path.join(ROOT, "lab")


def b64png(img):
    buf = io.BytesIO(); img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def pack(man, max_w=2048, max_h=2048):
    items = []
    for n, e in man["effects"].items():
        for v in e["variants"]:
            im = Image.open(os.path.join(A, "sheets", f"{n}_{v}.png")).convert("RGBA")
            items.append((f"{n}_{v}", im))
    items.sort(key=lambda t: (-t[1].height, -t[1].width))
    widest = max(im.width for _, im in items)
    W = max(max_w, widest)
    atlases, sources = [], {}
    cur = None

    def new():
        return {"img": Image.new("RGBA", (W, max_h), (0, 0, 0, 0)), "x": 0, "y": 0, "row_h": 0, "used_h": 0}
    cur = new()
    for key, im in items:
        if cur["x"] + im.width > W:
            cur["x"] = 0; cur["y"] += cur["row_h"]; cur["row_h"] = 0
        if cur["y"] + im.height > max_h:
            atlases.append(cur); cur = new()
        cur["img"].paste(im, (cur["x"], cur["y"]))
        sources[key] = {"atlas": f"a{len(atlases)}", "x": cur["x"], "y": cur["y"]}
        cur["x"] += im.width; cur["row_h"] = max(cur["row_h"], im.height); cur["used_h"] = max(cur["used_h"], cur["y"] + im.height)
    atlases.append(cur)
    out = {}
    for i, a in enumerate(atlases):
        out[f"a{i}"] = b64png(a["img"].crop((0, 0, W, a["used_h"])))
    return sources, out


def main():
    man = json.load(open(os.path.join(A, "manifest.json"), encoding="utf-8"))
    sources, atlases = pack(man)
    chars = []
    files = sorted(glob.glob(os.path.join(LAB, "characters", "*.json")), key=lambda p: (0 if "knight" in p else 1, p))
    for jp in files:
        d = json.load(open(jp, encoding="utf-8"))
        d["id"] = os.path.splitext(os.path.basename(jp))[0]
        d["builtin"] = True
        d.pop("source", None)
        d["image"] = b64png(Image.open(os.path.join(LAB, "characters", d["image"])))
        for a in d.get("anims", {}).values():
            if a.get("image"):
                a["image"] = b64png(Image.open(os.path.join(LAB, "characters", a["image"])))
        chars.append(d)
    order = ["fireball", "combo_slash", "meteor", "chain_lightning", "poison_arrow", "heal", "frost_nova", "vampire_bite", "power_up", "black_hole", "judgment", "guard"]
    skills = []
    try:
        sys.path.insert(0, os.path.dirname(__file__))
        import gen_skills
        order += [k for k in gen_skills.RANGED] + [k for k in gen_skills.WEAPON]
    except Exception as ex:
        print("ranged order skipped:", ex)
    for k in order + sorted(set(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(LAB, "skills", "*.json"))) - set(order)):
        p = os.path.join(LAB, "skills", k + ".json")
        if os.path.exists(p):
            skills.append(json.load(open(p, encoding="utf-8")))
    tpl = open(os.path.join(WEB, "lab_template.html"), encoding="utf-8").read()
    rd = lambda f: open(os.path.join(WEB, f), encoding="utf-8").read()
    html = (tpl.replace("__PLAYER__", rd("pixel_fx.js")).replace("__CHAR__", rd("pixel_char.js")).replace("__SKILL__", rd("pixel_skill.js"))
               .replace("__MANIFEST__", json.dumps(man, ensure_ascii=False)).replace("__SOURCES__", json.dumps(sources))
               .replace("__ATLASES__", json.dumps(atlases)).replace("__CHARS__", json.dumps(chars, ensure_ascii=False))
               .replace("__SKILLS__", json.dumps(skills, ensure_ascii=False)))
    open(os.path.join(WEB, "lab.html"), "w", encoding="utf-8").write(html)
    print(f"lab.html {len(html) // 1024} KB, atlases {len(atlases)}, sheets {len(sources)}, chars {len(chars)}, skills {len(skills)}")


if __name__ == "__main__":
    main()
