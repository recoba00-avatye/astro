"""v159: 스킬 아이콘 아틀라스의 '제공 시트에서 고정 좌표로 잘린' 칸들의 틀 위치를 맞춘다.

예전 자르기는 시트마다 카드 위치가 조금씩 달라 어떤 칸은 틀이 한쪽으로 쏠리거나 잘리고
옆 카드 테두리가 보였다(트리·스킬 칸에서 아이콘 크기가 들쑥날쑥해 보이는 원인).
기준 칸(nova)의 틀 고리(바깥 R px)와 가장 잘 겹치는 이동량(dx,dy)을 찾아 그림을 옮기고,
고리 부분은 기준 틀로 통일한다. 원본 시트를 다시 받으면 crop 스크립트로 새로 자르는 게 더 좋다.

사용: python demo/tools/normalize_skill_tiles.py [--preview out.png]
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

UI = Path(__file__).resolve().parents[1] / "assets" / "ui"
REF, R, MAXS = "nova", 7, 12
# 이 칸들은 프레임이 딱 맞게 새로 잘린 것(apply_icon_sheet_v158.py)이거나 도트 대체 칸이라 건드리지 않는다.
SKIP_PREFIX = ("y_", "ui_", "tab_", "sk_")
SKIP = {"n_drain", "n_legion", "n_will", "n_army", "n_deathwave", "n_bone", "n_decay", "b_stormcry", "gu_cryo",
        "warp", "g_meteor", "g_chain", "g_nova", "g_cry", "gold"}


def user_keys():
    src = (Path(__file__).parent / "crop_user_icon_sheets.py").read_text(encoding="utf-8")
    ns = {}
    exec(src[src.index("SHEETS = {"):src.index("def crop_center")], ns)
    keys = set()
    for cls, active, passive in ns["SHEETS"].values():
        keys |= set(active) | set(passive) | {f"m_{cls}_{i}" for i in range(3)}
    return keys


def main(preview=None):
    data = json.loads((UI / "skill_icons.json").read_text(encoding="utf-8"))
    names = data["icons"]
    A = np.asarray(Image.open(UI / "skill_icons.png").convert("RGBA")).astype(np.float32)
    tile = lambda i: A[(i // 10) * 64:(i // 10) * 64 + 64, (i % 10) * 64:(i % 10) * 64 + 64].copy()
    ref = tile(names.index(REF)); rg = ref[..., :3].mean(2)
    ring = np.zeros((64, 64), bool); ring[:R] = ring[-R:] = True; ring[:, :R] = ring[:, -R:] = True
    keys = [k for k in names if k in user_keys() and k not in SKIP and not k.startswith(SKIP_PREFIX) and k != REF]
    done, before, after = [], [], []
    for k in keys:
        i = names.index(k); t = tile(i); g = t[..., :3].mean(2)
        best = None
        for dy in range(-MAXS, MAXS + 1):
            for dx in range(-MAXS, MAXS + 1):
                ys = slice(max(0, -dy), min(64, 64 - dy)); xs = slice(max(0, -dx), min(64, 64 - dx))
                sh = np.full((64, 64), np.nan, np.float32); sh[ys, xs] = g[ys.start + dy:ys.stop + dy, xs.start + dx:xs.stop + dx]
                m = ring & ~np.isnan(sh)
                if m.sum() < 600: continue
                e = float(np.mean((sh[m] - rg[m]) ** 2))
                if best is None or e < best[0]: best = (e, dx, dy)
        e, dx, dy = best
        ys = slice(max(0, -dy), min(64, 64 - dy)); xs = slice(max(0, -dx), min(64, 64 - dx))
        sh = ref.copy(); sh[ys, xs] = t[ys.start + dy:ys.stop + dy, xs.start + dx:xs.stop + dx]
        out = ref.copy(); out[~ring] = sh[~ring]
        A[(i // 10) * 64:(i // 10) * 64 + 64, (i % 10) * 64:(i % 10) * 64 + 64] = out
        done.append((k, dx, dy, round(e))); before.append(t); after.append(out)
    img = Image.fromarray(A.clip(0, 255).astype(np.uint8), "RGBA")
    img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(UI / "skill_icons.png", optimize=True)
    moved = [d for d in done if d[1] or d[2]]
    print(len(done), "칸 정리,", len(moved), "칸 이동")
    if preview:
        cols = 16; rows = (len(done) + cols - 1) // cols
        pv = Image.new("RGBA", (cols * 68, rows * 136), (90, 20, 90, 255))
        for j, (b, a) in enumerate(zip(before, after)):
            x, y = (j % cols) * 68, (j // cols) * 136
            pv.alpha_composite(Image.fromarray(b.astype(np.uint8), "RGBA"), (x, y))
            pv.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"), (x, y + 66))
        pv.save(preview)


if __name__ == "__main__":
    main(sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--preview" else None)
