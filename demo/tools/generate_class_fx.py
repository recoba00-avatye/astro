"""직업별 공격 도트 VFX 생성기.

python demo/tools/generate_class_fx.py

pixel_fx/sheets/ 에 한 줄 시트(cls_<이름>_<직업>.png)를 쓰고
pixel_fx/manifest.json · manifest-inline.js 에 항목을 병합한다.
  cls_swing  근접 베기 궤적 (knight, barb)        오른쪽(+x)을 향해 그림 → rotation 으로 방향
  cls_bolt   원거리 평타 투사체 (healer, sorc, necro, ranger)   머리가 +x
  cls_hit    타격 (모든 직업)   원형 링 없이 파편·빛살
  cls_crit   치명타 (모든 직업)
  cls_cast   손끝/활 시위 섬광 (healer, sorc, necro, ranger)
"""
import json, math, os, random
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..', 'pixel_fx')
SHEETS = os.path.join(ROOT, 'sheets')

PAL = {
    'knight': [(255, 255, 238), (255, 236, 160), (240, 190, 80), (178, 114, 40), (110, 64, 30)],
    'barb':   [(255, 244, 232), (214, 222, 226), (224, 62, 48), (150, 24, 30), (78, 10, 16)],
    'healer': [(255, 255, 240), (255, 240, 170), (250, 206, 90), (204, 140, 52), (130, 84, 30)],
    'sorc':   [(255, 255, 255), (200, 240, 255), (120, 200, 255), (90, 120, 230), (64, 56, 160)],
    'necro':  [(242, 238, 222), (150, 255, 175), (60, 196, 112), (32, 100, 74), (40, 28, 52)],
    'ranger': [(244, 240, 226), (190, 226, 120), (120, 178, 72), (150, 104, 60), (88, 58, 34)],
}
BONE = (226, 218, 194)
WOOD = [(176, 124, 72), (112, 72, 40)]


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)

    def px(self, x, y, c, alpha=255):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = (*c, alpha)

    def rect(self, x, y, w, h, c):
        for yy in range(int(round(y)), int(round(y)) + h):
            for xx in range(int(round(x)), int(round(x)) + w):
                self.px(xx, yy, c)

    def disc(self, x, y, r, c):
        for yy in range(int(y - r) - 1, int(y + r) + 2):
            for xx in range(int(x - r) - 1, int(x + r) + 2):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    self.px(xx, yy, c)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / max(1, n)
            self.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c)

    def plus(self, x, y, s, c, core=None):
        for d in range(-s, s + 1):
            self.px(x + d, y, c)
            self.px(x, y + d, c)
        if core:
            self.px(x, y, core)

    def diamond(self, x, y, r, c, core=None):
        for yy in range(-r, r + 1):
            for xx in range(-r, r + 1):
                if abs(xx) + abs(yy) <= r:
                    self.px(x + xx, y + yy, c)
        if core and r > 1:
            for yy in range(-(r - 1), r):
                for xx in range(-(r - 1), r):
                    if abs(xx) + abs(yy) <= r - 2:
                        self.px(x + xx, y + yy, core)

    def img(self):
        return Image.fromarray(self.a, 'RGBA')


def sheet(frames):
    w, h = frames[0].w, frames[0].h
    out = Image.new('RGBA', (w * len(frames), h))
    for i, f in enumerate(frames):
        out.paste(f.img(), (i * w, 0))
    return out


# ───────────────────────── 근접 베기 궤적 ─────────────────────────
def swing(cls):
    P = PAL[cls]
    heavy = cls == 'barb'
    W = H = 64
    cx, cy = W / 2 - (10 if heavy else 8), H / 2
    R = 27 if heavy else 25
    T = 12 if heavy else 9
    rnd = random.Random(7 if heavy else 3)
    frames = []
    N = 9
    span = math.radians(150 if heavy else 140)
    a_start = -span / 2
    drops = [(rnd.uniform(-.9, .9), rnd.uniform(18, 40), rnd.uniform(-8, 8)) for _ in range(9)]
    for f in range(N):
        c = Canvas(W, H)
        head = a_start + span * min(1, (f + 1) / 4.0)
        tail = a_start + span * max(0, (f - 2) / 5.0)
        length = max(1e-3, head - tail)
        fade = max(0, f - 5)
        for y in range(H):
            for x in range(W):
                dx, dy = x + .5 - cx, y + .5 - cy
                r = math.hypot(dx, dy)
                th = math.atan2(dy, dx)
                if th < tail or th > head:
                    continue
                k = (th - tail) / length          # 0 tail … 1 head
                t = T * (0.25 + 0.75 * k) * (1 - fade * 0.22)
                if t < 1 or r > R or r < R - t:
                    continue
                d = R - r
                if k < 0.18:
                    col = P[3]
                elif d < 1.2:
                    col = P[0] if fade < 2 else P[1]
                elif d < t * 0.45:
                    col = P[1]
                elif d < t * 0.8:
                    col = P[2]
                else:
                    col = P[3]
                c.px(x, y, col)
        # 칼끝 섬광
        if f < 5:
            hx, hy = cx + math.cos(head) * (R - 2), cy + math.sin(head) * (R - 2)
            if heavy:
                c.diamond(hx, hy, 2, P[1], P[0])
            else:
                c.plus(hx, hy, 3 if f in (2, 3) else 2, P[1], P[0])
        # 파편 (기사: 금빛 십자 / 야만용사: 피 방울)
        if f >= 2:
            tt = (f - 2) / 6
            for i, (ang, dist, lift) in enumerate(drops):
                if heavy:
                    bx = cx + math.cos(ang) * (R + dist * tt)
                    by = cy + math.sin(ang) * (R + dist * tt) + 26 * tt * tt + lift * tt
                    if tt < .95:
                        c.rect(bx, by, 2 if i % 3 else 1, 2 if i % 2 else 1, P[2] if i % 2 else P[3])
                elif i < 5:
                    bx = cx + math.cos(ang) * (R + 2 + dist * .45 * tt)
                    by = cy + math.sin(ang) * (R + 2 + dist * .45 * tt) - 6 * tt
                    if f % 2 == i % 2 and tt < .9:
                        c.plus(bx, by, 1, P[2], P[0])
                    elif tt < .9:
                        c.px(bx, by, P[1])
        frames.append(c)
    return frames, dict(w=W, h=H, frames=N, fps=24, loop=False, pivot=[int(cx), int(cy)], hit=2, anchor='center')


# ───────────────────────── 투사체 ─────────────────────────
def bolt(cls):
    P = PAL[cls]
    W, H = 30, 12
    frames = []
    N = 4
    hy = H // 2
    for f in range(N):
        c = Canvas(W, H)
        hx = W - 6
        if cls == 'healer':
            for i in range(10):                      # 꼬리 반짝이
                tx = hx - 4 - i * 1.8 - (f % 2)
                ty = hy + math.sin(i * 1.7 + f * 1.3) * (1 + i * .25)
                c.px(tx, ty, P[2] if i < 4 else P[3])
                if i % 4 == f % 4:
                    c.px(tx, ty - 1, P[1])
            c.disc(hx, hy, 3.2, P[2])
            c.disc(hx, hy, 2.2, P[1])
            c.rect(hx - 1, hy - 1, 2, 2, P[0])
            s = 4 if f % 2 == 0 else 3
            c.plus(hx, hy, s, P[1], P[0])
        elif cls == 'sorc':
            for i in range(9):
                tx = hx - 5 - i * 2
                ty = hy + ((i + f) % 3 - 1)
                c.px(tx, ty, P[2] if i < 3 else P[3])
                if (i + f) % 3 == 0:
                    c.px(tx - 1, ty + (1 if i % 2 else -1) * 2, P[1])
            # 얼음 결정 (길쭉한 마름모)
            for x in range(-6, 5):
                half = int(round((1 - abs(x + 1) / 6.0) * 3)) if x < 4 else 0
                for y in range(-half, half + 1):
                    col = P[3] if abs(y) == half else (P[1] if y < 0 else P[2])
                    c.px(hx + x, hy + y, col)
            c.px(hx + 4, hy, P[0]); c.px(hx + 3, hy, P[0]); c.px(hx + 2, hy - 1, P[0])
            if f % 2:
                c.px(hx - 2, hy - 2, P[0])
        elif cls == 'necro':
            for i in range(10):                      # 초록 망령 꼬리
                tx = hx - 6 - i * 1.7
                ty = hy + math.sin(i * .9 + f * 1.6) * (1 + i * .3)
                c.px(tx, ty, P[1] if i < 3 else (P[2] if i < 7 else P[3]))
            for x in range(-7, 5):                   # 뼈 가시
                half = 1 if x < 2 else (1 if x < 4 else 0)
                for y in range(-half, half + 1):
                    c.px(hx + x, hy + y, (130, 124, 104) if y == half and half else BONE)
            c.rect(hx - 8, hy - 2, 2, 5, BONE)
            c.px(hx - 8, hy, P[4])
            c.px(hx + 4, hy, P[0])
            if f % 2:
                c.px(hx + 1, hy - 2, P[1])
        else:  # ranger arrow
            hy = H // 2
            for x in range(0, 18):
                c.px(hx - 16 + x, hy, WOOD[0])
            c.px(hx - 16, hy + 1, WOOD[1])
            for x in range(3):                       # 깃
                c.px(hx - 16 + x, hy - 1 - (x % 2), P[0])
                c.px(hx - 16 + x, hy + 1 + (x % 2), P[1])
            c.rect(hx + 1, hy - 1, 3, 3, (210, 216, 226))
            c.px(hx + 4, hy, (255, 255, 255))
            for i in range(3):                       # 바람 자국
                if (i + f) % 2 == 0:
                    c.line(hx - 26 + i * 3, hy - 2 + i * 2, hx - 21 + i * 3, hy - 2 + i * 2, (220, 236, 200))
        frames.append(c)
    return frames, dict(w=W, h=H, frames=N, fps=16, loop=True, pivot=[W - 6, H // 2], hit=-1, anchor='projectile')


# ───────────────────────── 타격 / 치명타 ─────────────────────────
def hit(cls, crit=False):
    P = PAL[cls]
    S = 48 if crit else 32
    C = S / 2
    rnd = random.Random(hash((cls, crit)) & 0xffff)
    N = 9 if crit else 7
    nshard = 12 if crit else 7
    shards = [(i / nshard * math.tau + rnd.uniform(-.3, .3), rnd.uniform(.7, 1.2)) for i in range(nshard)]
    frames = []
    for f in range(N):
        c = Canvas(S, S)
        t = f / (N - 1)
        # 1) 중심 섬광 (첫 프레임들)
        if f == 0:
            c.diamond(C, C, 3 if crit else 2, P[1], P[0])
        elif f == 1:
            if cls in ('knight', 'healer'):
                c.plus(C, C, 7 if crit else 5, P[1], P[0]); c.plus(C, C, 2, P[0])
            else:
                c.diamond(C, C, 4 if crit else 3, P[2], P[0])
            for k in range(4):                       # 빛살
                a = k * math.pi / 2 + math.pi / 4
                L = (10 if crit else 6)
                c.line(C, C, C + math.cos(a) * L, C + math.sin(a) * L, P[1])
        elif f == 2 and crit:
            for k in range(8):
                a = k * math.pi / 4
                L = 16 if k % 2 == 0 else 10
                c.line(C + math.cos(a) * 3, C + math.sin(a) * 3, C + math.cos(a) * L, C + math.sin(a) * L, P[1] if k % 2 else P[0])
        # 2) 직업별 파편
        if f >= 1:
            for i, (a, sp) in enumerate(shards):
                d = (3 + (C - 4) * sp * (1 - (1 - t) ** 2))
                x, y = C + math.cos(a) * d, C + math.sin(a) * d
                if t > .92:
                    continue
                if cls == 'knight':
                    if i % 2 == 0:
                        c.plus(x, y, 1 if t > .5 else 2, P[2], P[0] if t < .4 else P[1])
                    else:
                        c.line(x, y, x - math.cos(a) * 3 * (1 - t), y - math.sin(a) * 3 * (1 - t), P[1])
                elif cls == 'barb':
                    y += 14 * t * t
                    s = 2 if i % 3 else 1
                    c.rect(x, y, s, s, P[2] if i % 2 else P[3])
                    if t < .5 and i % 2:
                        c.px(x - math.cos(a) * 2, y - math.sin(a) * 2, P[2])
                elif cls == 'healer':
                    y -= 6 * t
                    if i % 2 == 0:
                        c.plus(x, y, 1, P[2], P[0])
                    else:
                        c.px(x, y, P[1])
                elif cls == 'sorc':
                    if t < .55:
                        c.diamond(x, y, 1, P[2], None); c.px(x, y, P[0])
                    else:
                        c.px(x, y, P[1]); c.px(x + 1, y, P[3])
                elif cls == 'necro':
                    if i % 2 == 0:                    # 뼈 조각
                        c.rect(x, y + 8 * t * t, 2, 1, BONE)
                    else:                             # 영혼 연기 (위로)
                        yy = y - 10 * t
                        c.px(x, yy, P[1] if t < .4 else P[2])
                        c.px(x, yy + 1, P[2] if t < .4 else P[3])
                else:  # ranger: 나무 파편 + 잎
                    if i % 2 == 0:
                        c.line(x, y + 6 * t * t, x + math.cos(a) * 2, y + math.sin(a) * 2 + 6 * t * t, WOOD[0])
                    else:
                        c.rect(x, y - 2 * t, 2, 1, P[1] if t < .5 else P[2])
        # 3) 남은 기운 (원형 링 대신 위로 흩어지는 점)
        if f >= 3:
            for k in range(3 if crit else 2):
                x = C + math.cos(k * 2.3 + f) * (4 + k * 3)
                y = C - (f - 2) * 2 - k * 2
                c.px(x, y, P[2] if f < N - 2 else P[3])
        frames.append(c)
    return frames, dict(w=S, h=S, frames=N, fps=22, loop=False, pivot=[int(C), int(C)], hit=1, anchor='center')


# ───────────────────────── 시전 섬광 ─────────────────────────
def cast(cls):
    P = PAL[cls]
    S = 24
    C = S / 2
    frames = []
    N = 5
    for f in range(N):
        c = Canvas(S, S)
        if f == 0:
            c.diamond(C, C, 2, P[1], P[0])
        elif f == 1:
            c.plus(C, C, 5, P[1], P[0]); c.diamond(C, C, 1, P[0])
            for k in range(4):
                a = k * math.pi / 2 + math.pi / 4
                c.px(C + math.cos(a) * 4, C + math.sin(a) * 4, P[2])
        else:
            r = 3 + f * 2
            for k in range(6):
                a = k * math.tau / 6 + f * .3
                c.px(C + math.cos(a) * r, C + math.sin(a) * r * .8 - f, P[2] if f < 4 else P[3])
            if f == 2:
                c.plus(C, C, 2, P[1], P[0])
        frames.append(c)
    return frames, dict(w=S, h=S, frames=N, fps=24, loop=False, pivot=[int(C), int(C)], hit=0, anchor='center')


KO = {'cls_swing': '직업 베기', 'cls_bolt': '직업 평타 탄', 'cls_hit': '직업 타격', 'cls_crit': '직업 치명타', 'cls_cast': '직업 시전 섬광'}


def main():
    os.makedirs(SHEETS, exist_ok=True)
    jobs = {
        'cls_swing': (['knight', 'barb'], swing),
        'cls_bolt': (['healer', 'sorc', 'necro', 'ranger'], bolt),
        'cls_hit': (list(PAL), lambda c: hit(c, False)),
        'cls_crit': (list(PAL), lambda c: hit(c, True)),
        'cls_cast': (['healer', 'sorc', 'necro', 'ranger'], cast),
    }
    entries = {}
    for name, (variants, fn) in jobs.items():
        meta = None
        for v in variants:
            frames, m = fn(v)
            if meta and (m['w'], m['h'], m['frames']) != (meta['w'], meta['h'], meta['frames']):
                raise SystemExit(f'{name}: 변형마다 크기가 달라요 ({v})')
            meta = meta or m
            sheet(frames).save(os.path.join(SHEETS, f'{name}_{v}.png'))
        entries[name] = dict(category='class', ko=KO[name], desc='직업별 공격 연출 (generate_class_fx.py)', **meta,
                             variants=variants, default=variants[0], tags=[])
    mp = os.path.join(ROOT, 'manifest.json')
    m = json.load(open(mp, encoding='utf-8'))
    m['effects'].update(entries)
    txt = json.dumps(m, ensure_ascii=False, separators=(',', ':'))
    open(mp, 'w', encoding='utf-8').write(txt)
    open(os.path.join(ROOT, 'manifest-inline.js'), 'w', encoding='utf-8').write('window.PIXEL_FX_MANIFEST=' + txt + ';\n')
    print('ok', ', '.join(f'{k}×{len(v[0])}' for k, v in jobs.items()))


if __name__ == '__main__':
    main()
