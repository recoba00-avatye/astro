"""PixelFX core: palette-indexed pixel canvases, primitives, sheet export.

Each frame is an int16 "code" image: 0 = transparent, other values are
palette slots (group base + ramp index). Variants just swap palettes, so one
drawing produces every color version.
"""
import math, json, os
import numpy as np
from PIL import Image

# ---------- palette groups ----------
# M = main ramp (0 white core -> 5 darkest), S = smoke (0 light -> 3 dark),
# A = accent ramp (0 bright -> 3 dark)
GROUPS = {"M": (1, 6), "S": (20, 4), "A": (40, 4)}

PALETTES = {
    "steel":  {"M": ["#ffffff", "#e4f6ff", "#9fdcff", "#4f9de8", "#2f5bb8", "#1c2a66"],
               "A": ["#fff6c2", "#ffd84a", "#f09a2a", "#9a4a1a"]},
    "fire":   {"M": ["#ffffff", "#fff4a8", "#ffcc3a", "#ff8424", "#e0402a", "#7a1530"],
               "A": ["#ffffff", "#ffe08a", "#ff9a3a", "#b8401e"]},
    "ice":    {"M": ["#ffffff", "#e0fdff", "#9ff0ff", "#46c4f0", "#2a7fd6", "#223f8f"],
               "A": ["#ffffff", "#d8f8ff", "#8adfff", "#3a8ad0"],
               "S": ["#e6f4ff", "#a9c8e6", "#6f8fb8", "#3e5480"]},
    "dark":   {"M": ["#ffffff", "#f3d4ff", "#c27bff", "#8a3ce6", "#5420a8", "#2a0c55"],
               "A": ["#ffd6f4", "#ff6ad5", "#c02a9a", "#5e0f4f"],
               "S": ["#b8a6cc", "#7c6596", "#4c3866", "#2a1d3d"]},
    "holy":   {"M": ["#ffffff", "#fffbe0", "#ffeb7a", "#ffc93c", "#e08a24", "#8a4614"],
               "A": ["#ffffff", "#fff6c8", "#ffe68a", "#e0b040"]},
    "blood":  {"M": ["#ffffff", "#ffe4d6", "#ff8a6a", "#ff3a3a", "#c0143a", "#5c0a2a"],
               "A": ["#fffbe0", "#ffe066", "#ffb02e", "#b8601a"]},
    "poison": {"M": ["#ffffff", "#eaffc8", "#a8f05a", "#4fc83a", "#22894a", "#10403a"],
               "A": ["#f4ffd6", "#d6ff6a", "#8ad23a", "#3a7a2a"],
               "S": ["#c8d8b0", "#8aa47a", "#56704e", "#2f4230"]},
    "earth":  {"M": ["#ffffff", "#fff1d6", "#e8c48a", "#c08a4a", "#8a5a2e", "#4a2f1e"],
               "A": ["#ffffff", "#f6e2b8", "#c8a070", "#7a5434"],
               "S": ["#e0d2bc", "#b09a7e", "#7a6650", "#4a3c30"]},
    "electric": {"M": ["#ffffff", "#f0fdff", "#a8ecff", "#52bfff", "#3a6ae8", "#24237a"],
                 "A": ["#ffffff", "#fffbc0", "#ffe84a", "#e0a01a"]},
    "water":  {"M": ["#ffffff", "#d8f6ff", "#7fd8ff", "#2f9be8", "#1f5fb8", "#13306e"],
               "A": ["#ffffff", "#bff0ff", "#5ac8f0", "#2a78b8"],
               "S": ["#eefaff", "#b4dcf2", "#76a8d0", "#3e6a98"]},
    "wind":   {"M": ["#ffffff", "#eafff6", "#b8f5df", "#6fdcb8", "#3aa88f", "#1f5f5a"],
               "A": ["#ffffff", "#f0fff0", "#c8f0a0", "#7ab85a"],
               "S": ["#f0fff8", "#c0e8dc", "#88b8aa", "#4f7a72"]},
    "nature": {"M": ["#ffffff", "#f0ffd0", "#b6ea5c", "#62c23a", "#2f8a3a", "#1a4a2a"],
               "A": ["#fff0f6", "#ffb0d0", "#ff6aa0", "#c03a70"],
               "S": ["#e8f0c8", "#b0c890", "#7a9a5e", "#4a6a3a"]},
    "arcane": {"M": ["#ffffff", "#e8e0ff", "#b89cff", "#7a5cff", "#4a32c8", "#24186a"],
               "A": ["#ffffff", "#ffd0fa", "#ff7ae8", "#b02ab0"],
               "S": ["#d8d0f0", "#a090d0", "#6a58a0", "#3a2e66"]},
    "gold":   {"M": ["#ffffff", "#fff6c0", "#ffd84a", "#f0a020", "#b86a14", "#6a3a10"],
               "A": ["#ffffff", "#fff0a0", "#ffc83a", "#c07a1a"]},
    "heal":   {"M": ["#ffffff", "#e6ffe8", "#9effa8", "#4fe07a", "#22a85a", "#106040"],
               "A": ["#ffffff", "#fffbd0", "#fff07a", "#e0c03a"]},
    "mana":   {"M": ["#ffffff", "#dde8ff", "#8fb4ff", "#4a7aff", "#2a46c8", "#18206a"],
               "A": ["#ffffff", "#d0f0ff", "#7ad0ff", "#2a80d0"]},
    "pink":   {"M": ["#ffffff", "#ffe6f2", "#ffaad4", "#ff6aae", "#d03a7a", "#6a1a40"],
               "A": ["#ffffff", "#fff0f8", "#ffc0e0", "#e070a8"]},
    "rock":   {"M": ["#ffffff", "#e8e2d8", "#bdb2a2", "#8c8070", "#5c5248", "#33302c"],
               "A": ["#ffffff", "#f0e0c0", "#c8a878", "#806040"],
               "S": ["#e0d6c6", "#ada08c", "#786c5c", "#4a4238"]},
    "smoke":  {"M": ["#ffffff", "#e6e2ee", "#b8b2c6", "#86809a", "#58526c", "#332e44"],
               "A": ["#ffffff", "#f0f0f0", "#c0c0c8", "#80808c"]},
}
DEFAULT_SMOKE = ["#d2cadc", "#968cab", "#5f5574", "#352d47"]

VARIANT_KO = {"steel": "강철", "fire": "불", "ice": "얼음", "dark": "어둠", "holy": "신성",
              "blood": "피·붉은", "poison": "독", "earth": "흙", "electric": "번개", "water": "물",
              "wind": "바람", "nature": "자연", "arcane": "비전", "gold": "금", "heal": "회복",
              "mana": "마나", "pink": "분홍", "rock": "바위", "smoke": "연기"}


def hex_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


def lut_for(variant):
    p = PALETTES[variant]
    lut = np.zeros((64, 4), np.uint8)
    for g, (base, n) in GROUPS.items():
        cols = p.get(g) or (DEFAULT_SMOKE if g == "S" else p["M"][:4])
        for i in range(n):
            lut[base + i] = hex_rgba(cols[min(i, len(cols) - 1)])
    return lut


BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0) - 0.47


# ---------- noise ----------
def _smooth(t):
    return t * t * (3 - 2 * t)


class Noise:
    def __init__(self, seed, gw=32, gh=32):
        self.g = np.random.default_rng(seed).random((gh, gw))
        self.gw, self.gh = gw, gh

    def __call__(self, x, y):
        xi = np.floor(x).astype(int); yi = np.floor(y).astype(int)
        fx = _smooth(x - xi); fy = _smooth(y - yi)
        g = self.g; gw, gh = self.gw, self.gh
        a = g[yi % gh, xi % gw]; b = g[yi % gh, (xi + 1) % gw]
        c = g[(yi + 1) % gh, xi % gw]; d = g[(yi + 1) % gh, (xi + 1) % gw]
        return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

    def fbm(self, x, y, oct=2):
        s, amp, tot = 0.0, 1.0, 0.0
        for o in range(oct):
            s = s + amp * self(x * (2 ** o), y * (2 ** o))
            tot += amp; amp *= 0.5
        return s / tot


# ---------- canvas ----------
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.code = np.zeros((h, w), np.int16)
        Y, X = np.mgrid[0:h, 0:w]
        self.X = X + 0.5; self.Y = Y + 0.5
        self.bayer = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]

    def zeros(self):
        return np.zeros((self.h, self.w))

    def put(self, heat, grp="M", thr=0.12, dither=0.0, lo=0, hi=None, gamma=1.0, under=False, mask=None):
        """Quantise a 0..1 heat field into ramp bands. heat 1 -> index lo (brightest)."""
        base, n = GROUPS[grp]
        hi = n - 1 if hi is None else hi
        h = heat + dither * self.bayer
        m = (h > thr) & (heat > 0.001)
        t = np.clip((h - thr) / max(1e-6, 1 - thr), 0, 1) ** gamma
        idx = lo + np.minimum(np.floor((1 - t) * (hi - lo + 1)), hi - lo).astype(int)
        if under:
            m &= self.code == 0
        if mask is not None:
            m &= mask
        self.code[m] = (base + idx)[m]

    def dot(self, x, y, grp="M", idx=0, size=1):
        x, y = int(math.floor(x)), int(math.floor(y))
        base, n = GROUPS[grp]
        idx = max(0, min(n - 1, int(idx)))
        for dy in range(size):
            for dx in range(size):
                if 0 <= x + dx < self.w and 0 <= y + dy < self.h:
                    self.code[y + dy, x + dx] = base + idx

    def line(self, x0, y0, x1, y1, grp="M", i0=0, i1=None):
        """1px Bresenham line, ramp index fades from i0 (at x0,y0) to i1."""
        i1 = i0 if i1 is None else i1
        x0, y0, x1, y1 = int(round(x0 - .5)), int(round(y0 - .5)), int(round(x1 - .5)), int(round(y1 - .5))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        steps = max(dx, -dy, 1)
        k = 0
        while True:
            self.dot(x0 + .5, y0 + .5, grp, round(i0 + (i1 - i0) * k / steps))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy
            k += 1

    def sparkle(self, x, y, size, grp="M", idx=0):
        """Tiny pixel star: centre + arms of length `size`."""
        self.dot(x, y, grp, idx)
        for k in range(1, size + 1):
            ii = idx + (1 if k == size and size > 1 else 0)
            for ddx, ddy in ((k, 0), (-k, 0), (0, k), (0, -k)):
                self.dot(x + ddx, y + ddy, grp, ii)

    def icon(self, name, x, y, dim=0, scale=1, flip=False, outline=True, center=True):
        """Draw a pixel icon (icons.py). dim shifts every colour darker by N steps."""
        from icons import ICONS
        rows = ICONS[name]
        h = len(rows); w = len(rows[0])
        if center:
            x -= w * scale / 2; y -= h * scale / 2
        for r, row in enumerate(rows):
            for col, ch in enumerate(row):
                if ch == ".":
                    continue
                cc = (w - 1 - col) if flip else col
                if ch == "w":
                    g, i = "M", 0
                elif ch.isdigit():
                    g, i = "M", int(ch)
                    if i == 5 and not outline:
                        continue
                else:
                    g, i = "A", ord(ch) - 97
                i = min(GROUPS[g][1] - 1, i + dim)
                self.dot(x + cc * scale, y + r * scale, g, i, scale)

    # ----- heat primitives (return arrays) -----
    def dist(self, cx, cy, sy=1.0):
        return np.hypot(self.X - cx, (self.Y - cy) / sy)

    def disc(self, cx, cy, r, sy=1.0):
        return np.clip(1 - self.dist(cx, cy, sy) / max(r, 1e-3), 0, 1)

    def ring(self, cx, cy, r, th, sy=1.0):
        return np.clip(1 - np.abs(self.dist(cx, cy, sy) - r) / max(th, 1e-3), 0, 1)

    def star(self, cx, cy, lx, ly, w, rot=0.0):
        """Four-point star: two tapered diamonds."""
        c, s = math.cos(rot), math.sin(rot)
        dx = self.X - cx; dy = self.Y - cy
        u = dx * c + dy * s; v = -dx * s + dy * c
        a = 1 - (np.abs(u) / max(lx, 1e-3) + np.abs(v) / max(w, 1e-3))
        b = 1 - (np.abs(v) / max(ly, 1e-3) + np.abs(u) / max(w, 1e-3))
        return np.clip(np.maximum(a, b), 0, 1)

    def seg(self, x0, y0, x1, y1, w0, w1=None, curve=0.0):
        """Lens / tapered segment. Returns (heat, s) where s is 0..1 along the segment."""
        w1 = w0 if w1 is None else w1
        vx, vy = x1 - x0, y1 - y0
        L = math.hypot(vx, vy) or 1e-3
        ux, uy = vx / L, vy / L
        px = self.X - x0; py = self.Y - y0
        s = (px * ux + py * uy) / L
        d = (-px * uy + py * ux) - curve * np.sin(np.pi * np.clip(s, 0, 1)) * L
        sc = np.clip(s, 0, 1)
        w = w0 + (w1 - w0) * sc
        heat = np.where((s >= 0) & (s <= 1), np.clip(1 - np.abs(d) / np.maximum(w, 1e-3), 0, 1), 0)
        return heat, s

    def lens(self, x0, y0, x1, y1, wmax, head=1.0, tail=0.0, curve=0.0, peak=0.5):
        """Slash lens drawn between tail..head (0..1 along the line), thickest at `peak`."""
        vx, vy = x1 - x0, y1 - y0
        L = math.hypot(vx, vy) or 1e-3
        ux, uy = vx / L, vy / L
        px = self.X - x0; py = self.Y - y0
        s = (px * ux + py * uy) / L
        d = (-px * uy + py * ux) - curve * np.sin(np.pi * np.clip(s, 0, 1)) * L
        span = max(head - tail, 1e-3)
        q = np.clip((s - tail) / span, 0, 1)
        prof = np.where(q < peak, q / peak, (1 - q) / (1 - peak))
        w = wmax * np.clip(prof, 0, 1) ** 0.6
        inside = (s >= tail) & (s <= head)
        heat = np.where(inside, np.clip(1 - np.abs(d) / np.maximum(w, 0.35), 0, 1), 0)
        return heat

    def spiky(self, cx, cy, r_in, r_out, n, phase=0.0, sharp=1.6):
        dx = self.X - cx; dy = self.Y - cy
        th = np.arctan2(dy, dx)
        x = th * n / (2 * np.pi) + phase
        tri = 1 - 2 * np.abs((x - np.floor(x)) - 0.5)
        redge = r_in + (r_out - r_in) * tri ** sharp
        return np.clip(1 - np.hypot(dx, dy) / redge, 0, 1)


# ---------- particles ----------
class Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "age", "g", "drag", "kind", "size")

    def __init__(self, x, y, vx, vy, life, g=0.0, drag=1.0, kind=0, size=1):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.life, self.age, self.g, self.drag, self.kind, self.size = life, 0, g, drag, kind, size

    def step(self):
        self.x += self.vx; self.y += self.vy
        self.vy += self.g
        self.vx *= self.drag; self.vy *= self.drag
        self.age += 1

    @property
    def alive(self):
        return self.age < self.life

    @property
    def k(self):  # 0 at birth -> 1 at death
        return self.age / max(1, self.life)


def draw_streak(c, p, grp="M", length=1.0, i_head=0, i_tail=3):
    """Draw a particle as a short streak along its velocity."""
    ex = p.x - p.vx * length; ey = p.y - p.vy * length
    c.line(ex, ey, p.x, p.y, grp, i_tail, i_head)


# ---------- export ----------
def frames_to_sheet(frames, variant):
    lut = lut_for(variant)
    w, h = frames[0].w, frames[0].h
    sheet = np.zeros((h, w * len(frames), 4), np.uint8)
    for i, f in enumerate(frames):
        sheet[:, i * w:(i + 1) * w] = lut[f.code]
    return Image.fromarray(sheet, "RGBA")


def preview_strip(frames, variants, scale=4, bg=(22, 20, 38)):
    w, h = frames[0].w, frames[0].h
    n = len(frames)
    pad = 2
    out = Image.new("RGBA", ((w * scale + pad) * n, (h * scale + pad) * len(variants)), bg + (255,))
    for r, v in enumerate(variants):
        sh = frames_to_sheet(frames, v)
        for i in range(n):
            fr = sh.crop((i * w, 0, (i + 1) * w, h)).resize((w * scale, h * scale), Image.NEAREST)
            # faint frame border
            out.paste(fr, (i * (w * scale + pad), r * (h * scale + pad)), fr)
    return out
