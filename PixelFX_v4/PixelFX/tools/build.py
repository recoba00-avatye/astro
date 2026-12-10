"""Build every PixelFX sheet + manifest.json.

python tools/build.py                 # everything
python tools/build.py --cat fire      # one category
python tools/build.py slash hit       # named effects
python tools/build.py --review        # also write review/<cat>.png (first colour, 3x)
python tools/build.py --preview       # also write preview/<fx>.png (all colours, 4x)
"""
import sys, os, json, importlib
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
from pxcore import frames_to_sheet, preview_strip, VARIANT_KO, PALETTES
import registry

MODULES = ["fx_attack", "fx_elements", "fx_elements2", "fx_status", "fx_misc", "fx_ranged", "fx_reward_ui", "fx_elem_more", "fx_more", "fx_weapons"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDON = os.path.join(ROOT, "addons", "pixel_fx")


def load_all():
    for m in MODULES:
        if os.path.exists(os.path.join(os.path.dirname(__file__), m + ".py")):
            importlib.import_module(m)
    return registry.EFFECTS


def review_sheet(rows, path, scale=3):
    pad = 4
    W = max(sum(fr[0].w * scale + 2 for _ in fr) for _, fr, _ in rows) + 140
    H = sum(fr[0].h * scale + pad for _, fr, _ in rows)
    out = Image.new("RGBA", (W, H), (22, 20, 38, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    y = 0
    for name, frames, v in rows:
        sh = frames_to_sheet(frames, v)
        w, h = frames[0].w, frames[0].h
        d.text((4, y + 4), name, fill=(200, 200, 230, 255))
        for i in range(len(frames)):
            fr = sh.crop((i * w, 0, (i + 1) * w, h)).resize((w * scale, h * scale), Image.NEAREST)
            out.paste(fr, (140 + i * (w * scale + 2), y), fr)
        y += h * scale + pad
    out.save(path)


def main():
    argv = sys.argv[1:]
    names = [a for a in argv if not a.startswith("--")]
    cat = None
    if "--cat" in argv:
        cat = argv[argv.index("--cat") + 1]
        names = [n for n in names if n != cat]
    effects = load_all()
    sheets = os.path.join(ADDON, "sheets"); os.makedirs(sheets, exist_ok=True)
    prev = os.path.join(ROOT, "preview"); os.makedirs(prev, exist_ok=True)
    rev = os.path.join(ROOT, "review"); os.makedirs(rev, exist_ok=True)
    man_path = os.path.join(ADDON, "manifest.json")
    old = json.load(open(man_path, encoding="utf-8")) if os.path.exists(man_path) else {}
    manifest = {"version": 2, "categories": dict(registry.CATEGORIES), "effects": {}, "variants_ko": VARIANT_KO,
                "palette_swatch": {k: v["M"][3] for k, v in PALETTES.items()}}
    review_rows = {}
    for name, meta in effects.items():
        sel = (not names and not cat) or name in names or meta["cat"] == cat
        if sel:
            frames = meta["fn"]()
            w, h = meta["size"]
            assert frames[0].w == w and frames[0].h == h, name
            for v in meta["variants"]:
                assert v in PALETTES, (name, v)
                frames_to_sheet(frames, v).save(os.path.join(sheets, f"{name}_{v}.png"), optimize=True)
            if "--preview" in argv:
                preview_strip(frames, meta["variants"]).save(os.path.join(prev, f"{name}.png"))
            review_rows.setdefault(meta["cat"], []).append((name, frames, meta["variants"][0]))
            nframes = len(frames)
        else:
            nframes = old.get("effects", {}).get(name, {}).get("frames")
            if nframes is None:
                continue
        manifest["effects"][name] = {
            "category": meta["cat"], "ko": meta["ko"], "desc": meta["desc"],
            "w": meta["size"][0], "h": meta["size"][1], "frames": nframes, "fps": meta["fps"], "loop": meta["loop"],
            "pivot": list(meta["pivot"]), "hit": meta["hit"], "anchor": meta["anchor"],
            "variants": meta["variants"], "default": meta["variants"][0], "tags": meta["tags"],
        }
    if "--review" in argv:
        for c, rows in review_rows.items():
            review_sheet(rows, os.path.join(rev, f"{c}.png"))
    json.dump(manifest, open(man_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n_eff = len(manifest["effects"]); n_var = sum(len(e["variants"]) for e in manifest["effects"].values())
    print(f"effects {n_eff}, sheets {n_var}")


if __name__ == "__main__":
    main()
