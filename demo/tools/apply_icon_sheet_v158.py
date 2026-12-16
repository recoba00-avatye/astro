"""사용자 제공 아이콘 시트를 테두리 자동 검출로 잘라 스킬 아이콘 아틀라스(skill_icons.png)에 넣는다.

사용: python demo/tools/apply_icon_sheet_v158.py <시트.png> [v158|v159]   (기본 v158)

v158 시트(5x4, 20칸):
칸 순서(왼→오, 위→아래): 질주, 포털, 생명 착취, 망자의 생명, 흑마법 집중, 망자의 군단, 죽음의 파동, 뼈 숙련,
부패의 장막, 폭풍 함성, 액화 질소탄, 파괴, 정밀, 극의, 연쇄, 갈증, 몰입, 철벽, 질풍, 불멸.
파괴~불멸 9칸은 모든 직업의 Lv30 분기(a/b)·Lv50 핵심(k) 노드에 탭 위치별로 들어간다.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

UI = Path(__file__).resolve().parents[1] / "assets" / "ui"
PRESETS = {}
PRESETS["v158"] = (5, 4, ["ui_runner", "ui_portal", "n_drain", "n_legion", "n_will", "n_army", "n_deathwave", "n_bone", "n_decay",
         "b_stormcry", "gu_cryo", "t0a", "t0b", "t0k", "t1a", "t1b", "t1k", "t2a", "t2b", "t2k"])
# v159 시트(5x3, 15칸): 순간이동, 별똥 심판, 폭풍 사슬, 서리 폭발, 전쟁의 함성 / 골드, 가방, 메뉴, 보석, 룬 / 신성, 화염, 번개, 냉기, 암흑
PRESETS["v159"] = (5, 3, ["warp", "g_meteor", "g_chain", "g_nova", "g_cry", "gold", "ui_bag", "ui_menu", "ui_gem", "ui_rune",
                          "tab_신성", "tab_화염", "tab_번개", "tab_냉기", "tab_망자"])
# 같은 그림을 다른 이름에도 쓰는 칸 (특성 탭 '폭풍'은 번개 그림)
ALIAS = {"tab_번개": ["tab_폭풍"]}
CLASSES = ["knight", "healer", "sorc", "ranger", "necro", "barb", "gunner"]


def _runs(p, th):
    on, out, st = p > th, [], None
    for i, v in enumerate(on):
        if v and st is None: st = i
        if not v and st is not None: out.append((st, i - 1)); st = None
    if st is not None: out.append((st, len(p) - 1))
    return out


def frames(img, cols=5, rows=4):
    """각 카드의 바깥 사각 테두리를 밝기 프로파일로 찾는다 (모서리 장식 뾰족이·라벨은 폭이 좁아 제외됨)."""
    g = np.asarray(img.convert("RGB")).astype(int).sum(2)
    m = g > 150
    H, W = g.shape
    # 1) 전체 투영으로 카드 열·행의 대략 중심
    def centers(prof, n):
        for th in (.3, .25, .35, .2, .4):
            rs = sorted(_runs(prof, th), key=lambda r: r[1] - r[0], reverse=True)[:n]
            if len(rs) == n: return sorted((a + b) / 2 for a, b in rs)
        raise SystemExit("카드 격자를 찾지 못함")
    xs = centers(m[int(H * .05):int(H * .95)].mean(0), cols)
    ys = centers(m[:, int(W * .05):int(W * .95)].mean(1), rows)
    sp = min(np.diff(xs).min(), np.diff(ys).min())
    out = []
    for cy in ys:
        for cx in xs:
            cx, cy = int(cx), int(cy)
            for _ in range(2):  # 2) 카드마다 테두리 찾고 중심 다시 맞춰 한 번 더
                w, b = int(sp * .53), int(sp * .4)
                reg = m[cy - b:cy + b, cx - w:cx + w]; c = np.where(reg.mean(0) > .55)[0]
                x0, x1 = cx - w + c[0], cx - w + c[-1]
                reg = m[cy - w:cy + w, cx - b:cx + b]; r = np.where(reg.mean(1) > .55)[0]
                y0, y1 = cy - w + r[0], cy - w + r[-1]
                # 카드 틀은 가로:세로 ≈ 1:0.96 — 위 제목 띠가 붙어 길어지면 아래 기준으로 자른다
                y0 = max(y0, y1 - round((x1 - x0) * .965))
                cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            out.append((x0, y0, x1, y1))
    return out


def main(path, preset="v158"):
    cols, rows_, ORDER = PRESETS[preset]
    src = Image.open(path).convert("RGBA")
    data = json.loads((UI / "skill_icons.json").read_text(encoding="utf-8"))
    names = data["icons"]
    atlas = Image.open(UI / "skill_icons.png").convert("RGBA")
    tiles = {}
    for key, (x0, y0, x1, y1) in zip(ORDER, frames(src, cols, rows_)):
        cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0)
        tiles[key] = src.crop((round(cx - s / 2), round(cy - s / 2), round(cx + s / 2), round(cy + s / 2))).resize((64, 64), Image.Resampling.LANCZOS)
    put = {}
    for key, tile in tiles.items():
        if key.startswith("t") and len(key) == 3:
            t, s = key[1], key[2]
            for cls in CLASSES:
                put[f"y_{cls}_{t}_{s}"] = tile
        else:
            put[key] = tile
            for alias in ALIAS.get(key, []):
                put[alias] = tile
    for key in put:
        if key not in names:
            names.append(key)
    rows = (len(names) + 9) // 10
    if atlas.height < rows * 64:
        bigger = Image.new("RGBA", (640, rows * 64), (0, 0, 0, 0)); bigger.paste(atlas, (0, 0)); atlas = bigger
    for key, tile in put.items():
        i = names.index(key)
        atlas.paste(tile, ((i % 10) * 64, (i // 10) * 64))
    data["rows"] = rows
    atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(UI / "skill_icons.png", optimize=True)
    (UI / "skill_icons.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(len(put), "tiles,", len(names), "icons,", rows, "rows")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "v158")
