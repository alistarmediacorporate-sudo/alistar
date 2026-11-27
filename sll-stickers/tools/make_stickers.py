"""Build the SLL Cargo animated Telegram sticker pack.

Usage:  python make_stickers.py [sticker_id ...]   (no ids = build all)

Outputs per sticker:
  stickers/NN_name.webm   - Telegram video sticker (VP9+alpha, 512x512, 2.9 s, 30 fps, no audio)
  preview/NN_name.png     - first frame (for review / pack listings)
"""
import glob
import math
import os
import random
import shutil
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stk  # noqa: E402
from stk import (BLUE, BLUE_D, BLUE_L, FX, KRAFT, NAVY, NFRAMES, ORANGE, SIZE, SKY,  # noqa: E402
                 WHITE, Lettering, glow, hop, place, pulse, rays, sll_badge, sticker_outline, tri,
                 warp_char, with_opacity)

ROOT = stk.ROOT
POSES = os.path.join(ROOT, "assets", "poses")
VIDEO = os.path.join(ROOT, "assets", "video_cut")
OUT = os.path.join(ROOT, "stickers")
PREV = os.path.join(ROOT, "preview")
TAU = 2 * math.pi


# ---------------------------------------------------------------- character --
class Sprite:
    """Pre-scaled, white-outlined character frames + feet anchor."""

    def __init__(self, frames, height, outline=7):
        bbs = [f.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox() for f in frames]
        x0 = min(b[0] for b in bbs)
        y0 = min(b[1] for b in bbs)
        x1 = max(b[2] for b in bbs)
        y1 = max(b[3] for b in bbs)
        s = height / (y1 - y0)
        w, h = round((x1 - x0) * s), round((y1 - y0) * s)
        self.frames = []
        for f in frames:
            c = f.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
            self.frames.append(sticker_outline(c, outline))
        pad = outline + 14
        self.anchor = (pad + w / 2, pad + h)
        self.w, self.h = w, h

    def frame(self, u, mode="pingpong"):
        n = len(self.frames)
        if n == 1:
            return self.frames[0]
        if mode == "pingpong":
            p = tri(u)
        else:
            p = u
        return self.frames[min(n - 1, int(round(p * (n - 1))))]


class Lazy:
    """Builds the Sprite only when a sticker that uses it is rendered."""

    def __init__(self, build):
        self._build, self._sp = build, None

    def __getattr__(self, k):
        if self._sp is None:
            self._sp = self._build()
        return getattr(self._sp, k)


def _load(path):
    return Image.open(path).convert("RGBA")


def pose(name, height):
    return Lazy(lambda: Sprite([_load(os.path.join(POSES, name + ".webp"))], height))


def video(a, b, height):
    """Frames a..b (1-based, inclusive) of the cut-out source video."""
    def b_():
        return Sprite([_load(os.path.join(VIDEO, "f%03d.webp" % k)) for k in range(a, b + 1)], height)
    return Lazy(b_)


def draw_char(canvas, sp, u, x, y, m=None, mode="pingpong", flip=False):
    m = m or {}
    im = sp.frame(u, mode)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    out, (ax, ay) = warp_char(im, m.get("sx", 1), m.get("sy", 1), m.get("rot", 0), m.get("bend", 0),
                              anchor=sp.anchor)
    stk.place_clipped(canvas, out, x + m.get("dx", 0) - ax, y + m.get("dy", 0) - ay)


# ---------------------------------------------------------------- motions ----
def M_still(u):
    return {}


def M_breathe(u, k=1):
    b = math.sin(TAU * u * k)
    return dict(sy=1 + 0.022 * b, sx=1 - 0.012 * b, bend=4 * math.sin(TAU * u))


def M_sway(u, bend=14, rot=2.5, k=1):
    return dict(bend=bend * math.sin(TAU * u * k), rot=rot * math.sin(TAU * u * k + 0.6),
                sy=1 + 0.015 * math.sin(TAU * u * 2 * k))


def M_bounce(u, n=2, height=34, squash=0.13):
    p = (u * n) % 1.0
    m = dict(sx=1, sy=1, dy=0)
    if p < 0.12:                      # anticipation squash
        q = math.sin(math.pi * p / 0.12)
        m.update(sy=1 - squash * 0.7 * q, sx=1 + squash * 0.5 * q)
    elif p < 0.62:                    # airborne
        q = (p - 0.12) / 0.5
        m.update(dy=-height * 4 * q * (1 - q), sy=1 + 0.06 * math.sin(math.pi * q), sx=1 - 0.03 * math.sin(math.pi * q))
    elif p < 0.80:                    # landing squash
        q = math.sin(math.pi * (p - 0.62) / 0.18)
        m.update(sy=1 - squash * q, sx=1 + squash * 0.7 * q)
    m["bend"] = 3 * math.sin(TAU * u * n)
    return m


def M_wiggle(u, amp=5, freq=4, bounce=6):
    return dict(rot=amp * math.sin(TAU * u * freq), dy=-abs(math.sin(TAU * u * freq)) * bounce,
                sy=1 + 0.03 * math.sin(TAU * u * freq * 2))


def M_nod(u, beats=(0.15, 0.55), depth=0.06):
    d = sum(pulse(u, b, 0.07) for b in beats)
    return dict(sy=1 - depth * d, sx=1 + depth * 0.4 * d, bend=3 * math.sin(TAU * u))


def M_bow(u):
    d = smoothstep_loop(u, 0.15, 0.45, 0.75)
    return dict(sy=1 - 0.07 * d, bend=-14 * d)


def smoothstep_loop(u, a, b, c):
    """0 until a, rises to 1 at b, back to 0 at c."""
    if u < a or u > c:
        return 0.0
    if u < b:
        return stk.smooth((u - a) / (b - a))
    return 1 - stk.smooth((u - b) / (c - b))


def M_run(u, steps=4):
    s = math.sin(TAU * u * steps)
    return dict(dy=-abs(s) * 12, rot=-4 + 2.5 * s, sy=1 + 0.04 * abs(s), sx=1 - 0.02 * abs(s), dx=3 * math.sin(TAU * u))


def M_fly(u):
    return dict(rot=7 * math.sin(TAU * u), dy=-12 * math.sin(TAU * u * 2), dx=10 * math.sin(TAU * u + 1.2),
                bend=-6 * math.sin(TAU * u))


def M_attention(u):
    j = pulse(u, 0.05, 0.05) + pulse(u, 0.55, 0.05)
    return dict(sy=1 + 0.05 * j, sx=1 - 0.03 * j, dy=-8 * j, bend=2 * math.sin(TAU * u))


# ---------------------------------------------------------------- text anims -
def T_wave(u, amp=7, cycles=2, ph=0.5):
    def f(it):
        a = TAU * cycles * u - it["idx"] * ph
        return dict(dy=-amp * math.sin(a), r=2.5 * math.sin(a + 1.2))
    return f


def T_beat(u, beats=(0.0, 0.5), amp=0.22, spread=0.03, lift=10):
    def f(it):
        k = sum(pulse(u, b + it["idx"] * spread, 0.045) for b in beats)
        return dict(s=1 + amp * k, dy=-lift * k)
    return f


def T_hopseq(u, start=0.05, step=0.03, h=20, dur=0.16):
    def f(it):
        k = hop(u, start + it["idx"] * step, dur)
        return dict(dy=-h * k, s=1 + 0.05 * k, r=-6 * k)
    return f


def T_shake(u, amp=6, freq=6):
    def f(it):
        a = TAU * freq * u + it["idx"] * 1.7
        return dict(r=amp * math.sin(a), dy=3 * math.sin(a * 1.3), dx=1.5 * math.cos(a))
    return f


def T_float(u, amp=4):
    def f(it):
        a = TAU * u + it["idx"] * 0.35
        return dict(dy=-amp * math.sin(a))
    return f


# ---------------------------------------------------------------- FX ---------
def fx_sparkles(fx, u, pts, color=WHITE, r=13, alpha=255):
    for k, (x, y) in enumerate(pts):
        ph = k * 0.37
        tw = 0.5 + 0.5 * math.sin(TAU * (u * 2 + ph))
        rr = r * (0.35 + 0.75 * tw)
        fx.sparkle(x, y, rr, color + (int(alpha * (0.4 + 0.6 * tw)),), rot=45 * u * 2 + k * 20)


def fx_hearts(fx, u, n=7, area=(40, 120, 472, 470), seed=3, colors=None, size=(12, 22), rise=260):
    rnd = random.Random(seed)
    colors = colors or [BLUE_L, WHITE, ORANGE, BLUE]
    for k in range(n):
        x0 = rnd.uniform(area[0], area[2])
        y0 = rnd.uniform(area[3] - 40, area[3])
        ph = rnd.random()
        c = colors[k % len(colors)]
        r = rnd.uniform(*size)
        p = (u + ph) % 1.0
        y = y0 - rise * p
        x = x0 + 12 * math.sin(TAU * (p * 1.5 + ph))
        a = math.sin(math.pi * p)
        fx.heart(x, y, r * (0.7 + 0.3 * a), c + (int(255 * min(1, a * 1.6)),), rot=10 * math.sin(TAU * p),
                 outline=WHITE + (int(255 * min(1, a * 1.6)),) if c != WHITE else BLUE_L + (int(255 * min(1, a * 1.6)),),
                 width=2.5)


def fx_confetti(fx, u, n=26, seed=7, speed=1, area=(0, 0, SIZE, SIZE), colors=None):
    rnd = random.Random(seed)
    colors = colors or [BLUE_L, ORANGE, WHITE, SKY, BLUE]
    H = area[3] - area[1] + 60
    for k in range(n):
        x0 = rnd.uniform(area[0], area[2])
        ph = rnd.random()
        c = colors[k % len(colors)]
        sp = speed * rnd.choice([1, 1, 2])
        y = area[1] - 30 + ((ph + u * sp) % 1.0) * H
        x = x0 + 14 * math.sin(TAU * (u * sp * 2 + ph))
        ang = TAU * (u * sp * 2 + ph)
        w, h = rnd.uniform(7, 11), rnd.uniform(3.5, 6)
        hh = h * abs(math.cos(ang))
        ca, sa = math.cos(ang * 0.7), math.sin(ang * 0.7)
        pts = [(-w, -hh), (w, -hh), (w, hh), (-w, hh)]
        pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
        fx.poly(pts, c + (255,))


def fx_burst(fx, u, cx, cy, n=10, r0=40, r1=150, cycles=2, color=ORANGE, seed=1, kind="star"):
    rnd = random.Random(seed)
    for k in range(n):
        ang = TAU * k / n + rnd.uniform(-0.2, 0.2)
        ph = rnd.random() * 0.3
        p = (u * cycles + ph) % 1.0
        r = r0 + (r1 - r0) * stk.smooth(p)
        a = 1 - p
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
        sz = 11 * (0.4 + 0.8 * math.sin(math.pi * p))
        col = (color if k % 2 == 0 else WHITE) + (int(255 * a),)
        if kind == "star":
            fx.star5(x, y, sz, col, rot=360 * p)
        else:
            fx.sparkle(x, y, sz * 1.2, col, rot=180 * p)


def fx_motion_arcs(fx, u, cx, cy, side=-1, color=WHITE):
    for k in range(3):
        p = (u * 3 + k * 0.33) % 1.0
        a = math.sin(math.pi * p)
        r = 26 + k * 14
        if side < 0:
            fx.arc(cx, cy, r, 150, 210, color + (int(230 * a),), 6)
        else:
            fx.arc(cx, cy, r, -30, 30, color + (int(230 * a),), 6)


def fx_speedlines(fx, u, rows, color=WHITE, length=(50, 110), speed=2, seed=4, alpha=200, width=6):
    rnd = random.Random(seed)
    for k, y in enumerate(rows):
        L = rnd.uniform(*length)
        ph = rnd.random()
        x = SIZE + 60 - ((u * speed + ph) % 1.0) * (SIZE + 200)
        fx.line([(x, y), (x + L, y)], color + (alpha,), width)


def fx_clouds(fx, u, items, speed=1, color=WHITE, alpha=235):
    for (y, s, ph) in items:
        x = SIZE + 90 - ((u * speed + ph) % 1.0) * (SIZE + 180)
        fx.cloud(x, y, s, color + (alpha,))


def fx_check(fx, x, y, r, prog=1.0, scale=1.0):
    r *= scale
    fx.circle(x, y, r + 5, WHITE + (255,))
    fx.circle(x, y, r, BLUE + (255,))
    p1, p2, p3 = (x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.36), (x + r * 0.5, y - r * 0.32)
    if prog <= 0:
        return
    if prog < 0.4:
        q = prog / 0.4
        fx.line([p1, (p1[0] + (p2[0] - p1[0]) * q, p1[1] + (p2[1] - p1[1]) * q)], WHITE + (255,), r * 0.22)
    else:
        q = min(1, (prog - 0.4) / 0.6)
        fx.line([p1, p2, (p2[0] + (p3[0] - p2[0]) * q, p2[1] + (p3[1] - p2[1]) * q)], WHITE + (255,), r * 0.22)


def crescent(x, y, r, color=ORANGE, rot=-20):
    fx = FX()
    fx.circle(x, y, r, color + (255,))
    a = math.radians(rot)
    ox, oy = x + r * 0.42 * math.cos(a), y + r * 0.42 * math.sin(a)
    fx.d.ellipse([(ox - r * 0.86) * 2, (oy - r * 0.86) * 2, (ox + r * 0.86) * 2, (oy + r * 0.86) * 2], fill=(0, 0, 0, 0))
    return fx.done()


def fx_zzz(canvas, u, x, y):
    for k in range(3):
        p = (u * 1 + k / 3) % 1.0
        a = min(1.0, math.sin(math.pi * p) * 1.6)
        L = Lettering("z", size=int(22 + 26 * p))
        L.draw(canvas, x + 70 * p + 8 * math.sin(TAU * p), y - 95 * p,
               fn=lambda it: dict(a=a, r=-12 + 12 * math.sin(TAU * p)))


def fx_clock(fx, u, x, y, r):
    fx.circle(x, y, r + 5, WHITE + (255,))
    fx.circle(x, y, r, BLUE + (255,))
    fx.circle(x, y, r - 6, WHITE + (255,))
    for k in range(12):
        a = TAU * k / 12
        r0 = r - 12 if k % 3 == 0 else r - 10
        fx.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + (r - 8) * math.cos(a), y + (r - 8) * math.sin(a))],
                BLUE + (255,), 3 if k % 3 == 0 else 1.5)
    am = TAU * u * 2 - math.pi / 2
    ah = TAU * u / 6 - math.pi / 2 + 0.9
    fx.line([(x, y), (x + (r - 16) * math.cos(am), y + (r - 16) * math.sin(am))], ORANGE + (255,), 4)
    fx.line([(x, y), (x + (r - 26) * math.cos(ah), y + (r - 26) * math.sin(ah))], NAVY + (255,), 5)
    fx.circle(x, y, 4, NAVY + (255,))


def fx_puffs(fx, u, pts, steps=4):
    for k, (x, y) in enumerate(pts):
        p = (u * steps + k * 0.5) % 1.0
        a = 1 - p
        r = 6 + 16 * p
        fx.circle(x - 30 * p, y - 6 * p, r, WHITE + (int(200 * a),))


def fx_drop(fx, u, x, y):
    p = (u * 1.0) % 1.0
    yy = y + 26 * stk.smooth(min(1, p / 0.7))
    a = 1 - stk.smooth(max(0, (p - 0.7) / 0.3))
    s = 13
    fx.poly([(x, yy - s * 1.6), (x + s * 0.8, yy), (x - s * 0.8, yy)], SKY + (int(255 * a),))
    fx.circle(x, yy + s * 0.15, s * 0.82, SKY + (int(255 * a),))
    fx.circle(x - 3, yy + 1, s * 0.25, WHITE + (int(220 * a),))


def fx_steam(fx, u, x, y):
    for k in range(3):
        p = (u * 1 + k / 3) % 1.0
        a = math.sin(math.pi * p) * 0.9
        pts = []
        for j in range(8):
            t = j / 7
            pts.append((x + (k - 1) * 18 + 9 * math.sin(TAU * (t * 1.2 + p)), y - 20 - 70 * p - 40 * t))
        fx.line(pts, WHITE + (int(220 * a),), 5)


# ---------------------------------------------------------------- scene ------
def render(spec, outdir):
    rays_cache = {}
    for i in range(NFRAMES):
        u = i / NFRAMES
        cv = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        for f in spec.get("back", []):
            r = f(u, cv)
            if isinstance(r, Image.Image):
                cv.alpha_composite(r)
        ch = spec["char"]
        draw_char(cv, ch["sprite"], u, ch["x"], ch["y"], ch.get("motion", M_still)(u), ch.get("mode", "pingpong"),
                  ch.get("flip", False))
        for f in spec.get("front", []):
            r = f(u, cv)
            if isinstance(r, Image.Image):
                cv.alpha_composite(r)
        t = spec["text"]
        g = t.get("global", lambda u: {})(u)
        ty = max(t["y"], t["L"].h / 2 + 14)      # keep a safe margin from the top edge
        t["L"].draw(cv, t["x"] + g.get("dx", 0), ty + g.get("dy", 0), fn=t["anim"](u), scale=g.get("s", 1.0),
                    rot=g.get("r", 0.0))
        b = spec.get("badge", "br")
        if b:
            bd = sll_badge(30)
            if b == "br":
                cv.alpha_composite(bd, (SIZE - bd.width - 6, SIZE - bd.height - 6))
            elif b == "tr":
                cv.alpha_composite(bd, (SIZE - bd.width - 6, 6))
            elif b == "bl":
                cv.alpha_composite(bd, (6, SIZE - bd.height - 6))
            elif b == "tl":
                cv.alpha_composite(bd, (6, 6))
        cv.save(os.path.join(outdir, "%03d.png" % i))


def L(lines, size, max_w=470):
    return Lettering(lines, size=size, max_w=max_w)


def layer(fn):
    """Wrap an FX(fx, u) drawer into a layer callable (u, canvas) -> image."""
    def f(u, cv):
        fx = FX()
        fn(fx, u)
        return fx.done()
    return f


_ray_cache = {}


def ray_layer(cx, cy, n=14, r0=40, r1=260, color=WHITE, alpha=60, width=9, turns=1):
    def f(u, cv):
        rot = (360 / n) * u * turns
        return rays(cx, cy, n, r0, r1, rot, color, alpha, width)
    return f


def glow_layer(cx, cy, r, color, alpha=110, beat=0.15):
    base = glow(cx, cy, r, color, alpha)

    def f(u, cv):
        k = 0.8 + beat * math.sin(TAU * u * 2)
        return with_opacity(base, k)
    return f


# ---------------------------------------------------------------- the pack ---
def specs():
    S = {}

    # 01 Assalomu alaykum — real video wave
    sp = video(15, 49, 330)
    S["01_assalomu_alaykum"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: dict(bend=4 * math.sin(TAU * u))),
        back=[glow_layer(256, 330, 230, BLUE_L, 90)],
        front=[layer(lambda fx, u: (fx_motion_arcs(fx, u, 150, 250, -1), fx_sparkles(fx, u, [(70, 300), (440, 260), (420, 380)], WHITE, 12)))],
        text=dict(L=L(["Assalomu", "alaykum!"], 64), x=256, y=0, anim=lambda u: T_wave(u, 7, 2)))

    # 02 Va alaykum assalom — hand comes down from the wave onto the heart
    sp = video(57, 100, 330)
    S["02_va_alaykum_assalom"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: dict(bend=3 * math.sin(TAU * u))),
        back=[ray_layer(256, 330, 12, 60, 280, WHITE, 45)],
        front=[layer(lambda fx, u: fx_sparkles(fx, u, [(90, 260), (430, 230), (110, 420), (420, 410)], WHITE, 12))],
        text=dict(L=L(["Va alaykum", "assalom!"], 64), x=256, y=0, anim=lambda u: T_hopseq(u, 0.1, 0.03, 14)))

    # 03 Rahmat — arms open + floating hearts
    sp = video(117, 146, 340)
    S["03_rahmat"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: dict(bend=3 * math.sin(TAU * u))),
        back=[layer(lambda fx, u: fx_hearts(fx, u, 9, (50, 170, 462, 470), seed=11, size=(16, 28), rise=300))],
        front=[layer(lambda fx, u: fx_hearts(fx, u, 5, (40, 300, 472, 490), seed=5, size=(13, 20), rise=220))],
        text=dict(L=L("Rahmat!", 92), x=256, y=78, anim=lambda u: T_beat(u, (0.0, 0.16, 0.5, 0.66), 0.14, 0.0, 6)))

    # 04 Zo'r — laughing, star burst, shaky text
    sp = video(149, 170, 345)
    S["04_zor"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_wiggle(u, 3, 3, 8)),
        back=[ray_layer(256, 300, 16, 70, 300, ORANGE, 70, 8, 2),
              layer(lambda fx, u: fx_burst(fx, u, 256, 300, 12, 120, 250, 2, ORANGE))],
        text=dict(L=L("Zoʻr!", 112), x=256, y=80, anim=lambda u: T_shake(u, 7, 6)))

    # 05 Xush kelibsiz — steps forward with open arms, confetti
    sp = video(170, 187, 350)
    S["05_xush_kelibsiz"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: dict(bend=3 * math.sin(TAU * u))),
        back=[layer(lambda fx, u: fx_confetti(fx, u, 22, seed=2, area=(10, 150, 502, 512)))],
        front=[layer(lambda fx, u: fx_confetti(fx, u, 10, seed=9, area=(10, 150, 502, 512)))],
        text=dict(L=L(["Xush", "kelibsiz!"], 72), x=256, y=0, anim=lambda u: T_hopseq(u, 0.05, 0.035, 18)))

    # 06 Omin — dua, slowly turning light rays
    sp = pose("p01_omin", 385)
    S["06_omin"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_breathe(u)),
        back=[ray_layer(256, 330, 16, 60, 300, SKY, 70, 8), glow_layer(256, 300, 220, WHITE, 70)],
        front=[layer(lambda fx, u: fx_sparkles(fx, u, [(110, 230), (400, 220), (80, 380), (440, 360), (256, 150)], ORANGE, 13))],
        text=dict(L=L("Omin", 104), x=256, y=78, anim=lambda u: T_float(u, 5)))

    # 07 Alhamdulillah
    sp = pose("p02_alhamdulillah", 385)
    S["07_alhamdulillah"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_breathe(u)),
        back=[glow_layer(256, 330, 240, SKY, 120)],
        front=[layer(lambda fx, u: fx_sparkles(fx, u, [(100, 250), (410, 240), (90, 420), (430, 420)], WHITE, 12))],
        text=dict(L=L("Alhamdulillah", 70, 470), x=256, y=74, anim=lambda u: T_wave(u, 5, 1, 0.35)))

    # 08 Insha Alloh
    sp = pose("p03_insha", 380)
    S["08_insha_alloh"] = dict(
        char=dict(sprite=sp, x=262, y=506, motion=lambda u: M_sway(u, 8, 1.5)),
        back=[glow_layer(256, 330, 230, BLUE_L, 80)],
        front=[layer(lambda fx, u: fx_sparkles(fx, u, [(150, 165), (120, 200), (180, 140), (420, 300)], ORANGE, 12))],
        text=dict(L=L("Insha Alloh", 80), x=256, y=70, anim=lambda u: T_wave(u, 6, 1, 0.45)))

    # 09 Masha Alloh — amazed, stars popping
    sp = pose("p04_masha", 385)
    S["09_masha_alloh"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_wiggle(u, 2.5, 4, 5)),
        back=[layer(lambda fx, u: fx_burst(fx, u, 256, 300, 10, 100, 230, 2, ORANGE, seed=4, kind="sparkle"))],
        front=[layer(lambda fx, u: fx_sparkles(fx, u, [(185, 250), (330, 245)], WHITE, 14))],
        text=dict(L=L("Masha Alloh!", 76), x=256, y=70, anim=lambda u: T_beat(u, (0.0, 0.5), 0.2)))

    # 10 Barakalloh — polite bow
    sp = pose("p05_baraka", 385)
    S["10_barakalloh"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=M_bow),
        back=[ray_layer(256, 330, 12, 70, 280, WHITE, 40)],
        front=[layer(lambda fx, u: fx_hearts(fx, u, 4, (90, 250, 430, 430), seed=21, size=(10, 15), rise=160))],
        text=dict(L=L("Barakalloh", 84), x=256, y=70, anim=lambda u: T_wave(u, 5, 1, 0.4)))

    # 11 Albatta — thumbs up + wink, bounce
    sp = pose("p06_thumbsup", 375)
    S["11_albatta"] = dict(
        char=dict(sprite=sp, x=262, y=506, motion=lambda u: M_bounce(u, 2, 22, 0.1)),
        back=[ray_layer(200, 260, 14, 40, 200, ORANGE, 60, 10, 2)],
        front=[layer(lambda fx, u: fx_burst(fx, u, 150, 225, 8, 30, 110, 2, ORANGE, seed=8, kind="sparkle"))],
        text=dict(L=L("Albatta!", 96), x=256, y=78, anim=lambda u: T_hopseq(u, 0.1, 0.04, 16)))

    # 12 Xo'p bo'ladi — salute
    sp = pose("p07_salute", 385)
    S["12_xop_boladi"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=M_attention),
        back=[glow_layer(256, 330, 230, BLUE_L, 80)],
        front=[layer(lambda fx, u: fx_sparkles(fx, u, [(120, 200), (400, 260), (90, 380)], WHITE, 12))],
        text=dict(L=L("Xoʻp boʻladi!", 78), x=256, y=70, anim=lambda u: T_hopseq(u, 0.06, 0.03, 16)))

    # 13 Yukingiz yo'lda — running with the parcel
    sp = pose("p08_running", 305)
    S["13_yukingiz_yolda"] = dict(
        char=dict(sprite=sp, x=262, y=494, motion=M_run),
        back=[layer(lambda fx, u: (fx_clouds(fx, u, [(250, 36, 0.1), (380, 28, 0.55), (200, 22, 0.8)], 1, SKY, 170),
                                   fx_speedlines(fx, u, [240, 300, 360, 420], WHITE, (60, 120), 3, 4, 220, 7),
                                   fx.plane(SIZE + 60 - ((u * 1) % 1.0) * (SIZE + 140), 200, 26, BLUE_L + (255,), -8)))],
        front=[layer(lambda fx, u: fx_puffs(fx, u, [(170, 488), (205, 492)], 4))],
        text=dict(L=L(["Yukingiz", "yoʻlda!"], 66), x=256, y=0, anim=lambda u: T_wave(u, 5, 2)))

    # 14 Yetkazildi — parcel delivered + check badge
    sp = pose("p09_box", 350)
    S["14_yetkazildi"] = dict(
        char=dict(sprite=sp, x=236, y=506, motion=lambda u: M_bounce(u, 1, 20, 0.1)),
        back=[layer(lambda fx, u: fx_confetti(fx, u, 18, seed=14, area=(10, 140, 502, 512)))],
        front=[layer(lambda fx, u: fx_check(fx, 420, 250, 38, prog=min(1, ((u - 0.05) % 1.0) / 0.25),
                                            scale=1 + 0.18 * pulse(u, 0.32, 0.05)))],
        text=dict(L=L("Yetkazildi!", 86), x=256, y=72, anim=lambda u: T_beat(u, (0.32,), 0.25)))

    # 15 Buyurtma qabul qilindi — clipboard + ticks
    sp = pose("p10_clipboard", 330)
    S["15_buyurtma_qabul"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_nod(u, (0.2, 0.7))),
        back=[glow_layer(256, 340, 230, BLUE_L, 80)],
        front=[layer(lambda fx, u: (fx_check(fx, 96, 330, 26, prog=min(1, (u % 1.0) / 0.2), scale=1 + 0.2 * pulse(u, 0.22, 0.05)),
                                    fx_check(fx, 430, 300, 22, prog=min(1, ((u - 0.45) % 1.0) / 0.2), scale=1 + 0.2 * pulse(u, 0.67, 0.05))))],
        text=dict(L=L(["Buyurtma", "qabul qilindi!"], 64), x=256, y=0, anim=lambda u: T_wave(u, 5, 1, 0.3)))

    # 16 Kutib turing... — watch, ticking clock, typing dots
    sp = pose("p11_watch", 380)

    def kutib_anim(u):
        k = (int((u * 2 % 1.0) * 4) + 3) % 4   # 3,0,1,2 visible dots, twice per loop

        def f(it):
            if it["ch"] == ".":
                d = it["idx"] - first_dot[0]
                return dict(a=1.0 if d < k else 0.0, dy=-7 * (1.0 if d == k - 1 else 0.0))
            return dict(dy=-3 * math.sin(TAU * u + it["idx"] * 0.3))
        return f
    Lk = L("Kutib turing...", 70, 440)
    first_dot = [min(it["idx"] for it in Lk.items if it["ch"] == ".")]
    S["16_kutib_turing"] = dict(
        char=dict(sprite=sp, x=230, y=506, motion=lambda u: M_sway(u, 6, 1.5, 1)),
        front=[layer(lambda fx, u: fx_clock(fx, u, 420, 250, 44))],
        text=dict(L=Lk, x=256, y=72, anim=kutib_anim))

    # 17 Juma muborak — tulips, crescent & twinkling stars
    sp = pose("p12_tulips", 335)
    S["17_juma_muborak"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_sway(u, 8, 1.2)),
        back=[glow_layer(256, 330, 240, SKY, 110),
              lambda u, cv: crescent(420, 215, 34, ORANGE, -30 + 4 * math.sin(TAU * u)),
              layer(lambda fx, u: [fx.star5(x, y, r * (0.6 + 0.4 * math.sin(TAU * (u * 2 + k * 0.3))), ORANGE + (255,), rot=10 * k)
                                   for k, (x, y, r) in enumerate([(80, 230, 12), (120, 300, 8), (460, 300, 9), (60, 400, 10), (440, 400, 8)])])],
        text=dict(L=L(["Juma", "muborak!"], 74), x=256, y=0, anim=lambda u: T_wave(u, 5, 1, 0.4)))

    # 18 Bayramingiz muborak — gift + confetti
    sp = pose("p13_gift", 330)
    S["18_bayramingiz_muborak"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_bounce(u, 2, 16, 0.08)),
        back=[layer(lambda fx, u: fx_confetti(fx, u, 26, seed=31))],
        front=[layer(lambda fx, u: fx_confetti(fx, u, 8, seed=33, area=(0, 160, SIZE, SIZE)))],
        text=dict(L=L(["Bayramingiz", "muborak!"], 70), x=256, y=0, anim=lambda u: T_hopseq(u, 0.05, 0.025, 16)))

    # 19 Ishlaringizga omad — cheering jump, star burst
    sp = pose("p14_cheer", 340)
    S["19_ishlaringizga_omad"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_bounce(u, 2, 30, 0.12)),
        back=[ray_layer(256, 330, 16, 60, 300, ORANGE, 55, 8, 2),
              layer(lambda fx, u: fx_burst(fx, u, 256, 300, 12, 110, 250, 2, ORANGE, seed=19))],
        text=dict(L=L(["Ishlaringizga", "omad!"], 68), x=256, y=0, anim=lambda u: T_wave(u, 6, 2)))

    # 20 Uzr — shy, sweat drop
    sp = pose("p15_shy", 385)
    S["20_uzr"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_sway(u, 10, 2.0, 2)),
        front=[layer(lambda fx, u: fx_drop(fx, u, 345, 170))],
        text=dict(L=L("Uzr...", 104), x=256, y=76, anim=lambda u: T_float(u, 4)))

    # 21 Xayrli tong — morning tea in a piyola, rising sun rays
    sp = pose("p16_tea", 380)
    S["21_xayrli_tong"] = dict(
        char=dict(sprite=sp, x=256, y=506, motion=lambda u: M_breathe(u)),
        back=[ray_layer(256, 330, 14, 80, 300, ORANGE, 65, 9), glow_layer(256, 330, 220, ORANGE, 70)],
        front=[layer(lambda fx, u: fx_steam(fx, u, 256, 330))],
        text=dict(L=L("Xayrli tong!", 82), x=256, y=72, anim=lambda u: T_wave(u, 5, 1, 0.4)))

    # 22 Xayrli tun — sleepy, moon, stars, Zzz
    sp = pose("p17_night", 380)
    S["22_xayrli_tun"] = dict(
        char=dict(sprite=sp, x=246, y=506, motion=lambda u: M_breathe(u)),
        back=[glow_layer(256, 330, 240, BLUE_D, 110),
              lambda u, cv: crescent(80, 200, 30, ORANGE, -20),
              layer(lambda fx, u: [fx.star5(x, y, r * (0.5 + 0.5 * math.sin(TAU * (u * 2 + k * 0.27))), WHITE + (255,), rot=12 * k)
                                   for k, (x, y, r) in enumerate([(140, 170, 9), (430, 330, 8), (60, 330, 7), (460, 420, 9)])])],
        front=[lambda u, cv: fx_zzz(cv, u, 360, 235)],
        text=dict(L=L("Xayrli tun!", 84), x=256, y=72, anim=lambda u: T_float(u, 4)))

    # 23 Tez va xavfsiz — flying like an airplane, clouds racing by
    sp = pose("p18_fly", 300)
    S["23_tez_va_xavfsiz"] = dict(
        char=dict(sprite=sp, x=256, y=492, motion=M_fly),
        back=[layer(lambda fx, u: (fx_clouds(fx, u, [(220, 40, 0.0), (330, 30, 0.45), (430, 46, 0.75)], 1, WHITE, 200),
                                   fx_speedlines(fx, u, [200, 260, 380, 450], SKY, (60, 120), 2, 8, 230, 6)))],
        front=[layer(lambda fx, u: fx.plane(SIZE + 60 - ((u * 1 + 0.5) % 1.0) * (SIZE + 140), 470, 22, BLUE_L + (255,), -4))],
        text=dict(L=L(["Tez va", "xavfsiz!"], 74), x=256, y=0, anim=lambda u: T_wave(u, 6, 2)))

    # 24 Ma'qul — satisfied nod + check stamp
    if os.path.exists(os.path.join(POSES, "p19_maqul.webp")):
        sp = pose("p19_maqul", 385)
        S["24_maqul"] = dict(
            char=dict(sprite=sp, x=246, y=506, motion=lambda u: M_nod(u, (0.12, 0.3, 0.62, 0.8), 0.05)),
            back=[glow_layer(256, 330, 230, BLUE_L, 80)],
            front=[layer(lambda fx, u: fx_check(fx, 420, 270, 36, prog=1, scale=1 + 0.18 * (pulse(u, 0.12, 0.05) + pulse(u, 0.62, 0.05))))],
            text=dict(L=L("Maʼqul!", 100), x=256, y=78, anim=lambda u: T_beat(u, (0.12, 0.62), 0.18)))

    # 25 Alloh rozi bo'lsin — hand on heart (video), soft rays
    sp = video(64, 112, 380)
    S["25_alloh_rozi_bolsin"] = dict(
        char=dict(sprite=sp, x=355, y=500, motion=lambda u: dict(bend=3 * math.sin(TAU * u))),
        back=[ray_layer(355, 300, 14, 70, 300, SKY, 55, 8), glow_layer(345, 300, 220, WHITE, 60)],
        front=[layer(lambda fx, u: (fx_sparkles(fx, u, [(470, 140), (220, 120), (480, 330)], ORANGE, 12),
                                    fx_hearts(fx, u, 4, (60, 330, 240, 470), seed=25, size=(12, 18), rise=180)))],
        text=dict(L=L(["Alloh", "rozi", "boʻlsin"], 70, 250), x=134, y=170, anim=lambda u: T_wave(u, 5, 1, 0.35)),
        badge="bl")
    return S


def build(sid, spec):
    tmp = tempfile.mkdtemp(prefix="stk_")
    try:
        render(spec, tmp)
        os.makedirs(OUT, exist_ok=True)
        os.makedirs(PREV, exist_ok=True)
        out = os.path.join(OUT, sid + ".webm")
        crf, kb = stk.encode_webm(tmp, out)
        shutil.copy(os.path.join(tmp, "000.png"), os.path.join(PREV, sid + ".png"))
        # keep a few frames for QA contact sheets
        qa = os.path.join(ROOT, ".qa", sid)
        os.makedirs(qa, exist_ok=True)
        for k in (0, 22, 44, 66):
            shutil.copy(os.path.join(tmp, "%03d.png" % k), os.path.join(qa, "%03d.png" % k))
        print("%-28s %4d kbps  %.0f KB" % (sid, crf, kb), flush=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    want = sys.argv[1:]
    S = specs()
    for sid, spec in S.items():
        if want and not any(sid.startswith(w) for w in want):
            continue
        build(sid, spec)
