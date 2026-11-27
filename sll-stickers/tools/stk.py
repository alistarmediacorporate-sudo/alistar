"""SLL Cargo Telegram video-sticker toolkit.

Renders 512x512 RGBA frames (30 fps, < 3 s, seamless loop) and encodes them
to WEBM/VP9 with alpha, the format Telegram accepts for video stickers.
"""
import math
import os
import random
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE = 512
FPS = 30
NFRAMES = 87            # 2.9 s  (Telegram limit: 3 s)
SS = 2                  # supersampling for vector shapes

# ---- SLL brand palette (sampled from the SLL logo + mascot) -----------------
BLUE_L = (22, 102, 243)     # #1666F3
BLUE = (16, 77, 236)        # #104DEC
BLUE_D = (12, 59, 230)      # #0C3BE6
NAVY = (9, 30, 130)         # #091E82
SKY = (120, 175, 255)
WHITE = (255, 255, 255)
ORANGE = (255, 168, 38)     # beak orange accent
KRAFT = (214, 160, 98)
KRAFT_D = (176, 122, 66)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
FONT_PATH = os.path.join(ASSETS, "fonts", "Nunito.ttf")
_font_cache = {}


def font(size, weight=1000):
    key = (size, weight)
    if key not in _font_cache:
        f = ImageFont.truetype(FONT_PATH, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        _font_cache[key] = f
    return _font_cache[key]


# ---- easing / loop helpers --------------------------------------------------
def u_of(i):
    return i / NFRAMES


def tri(u):
    """0->1->0 triangle over one loop."""
    u = u % 1.0
    return 2 * u if u < 0.5 else 2 - 2 * u


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_out_back(x, s=1.9):
    x = max(0.0, min(1.0, x))
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def ease_out_elastic(x):
    x = max(0.0, min(1.0, x))
    if x in (0, 1):
        return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi) / 3) + 1


def pulse(u, at, width=0.12):
    """Smooth bump (0..1..0) centred at loop position `at`, wraps around."""
    d = (u - at + 0.5) % 1.0 - 0.5
    x = d / width
    return math.exp(-x * x * 4)


def hop(u, at, dur=0.22):
    """Parabolic hop 0..1..0 starting at `at` lasting `dur` (loop-wrapped)."""
    d = (u - at) % 1.0
    if d > dur:
        return 0.0
    x = d / dur
    return 4 * x * (1 - x)


# ---- image helpers ----------------------------------------------------------
def load_rgba(path):
    return Image.open(path).convert("RGBA")


def trim(im, thr=8, pad=0):
    bb = im.getchannel("A").point(lambda v: 255 if v > thr else 0).getbbox()
    if bb is None:
        return im
    x0, y0, x1, y1 = bb
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def fit_h(im, h):
    s = h / im.height
    return im.resize((max(1, round(im.width * s)), max(1, round(h))), Image.LANCZOS)


def sticker_outline(im, width=7, color=WHITE, shadow=True):
    """Classic sticker look: white rim around the cut-out + soft navy shadow."""
    pad = width + 14
    a = np.asarray(im.getchannel("A"))
    a = np.pad(a, pad)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * width + 1, 2 * width + 1))
    rim = cv2.dilate(a, k)
    rim = cv2.GaussianBlur(rim, (3, 3), 0)
    out = Image.new("RGBA", (a.shape[1], a.shape[0]), (0, 0, 0, 0))
    if shadow:
        sh = cv2.GaussianBlur(rim, (0, 0), 5).astype(np.float32) * 0.35
        shimg = np.zeros(a.shape + (4,), np.uint8)
        shimg[..., 0], shimg[..., 1], shimg[..., 2] = NAVY
        shimg[..., 3] = sh.astype(np.uint8)
        s = Image.fromarray(shimg)
        out.alpha_composite(s, (0, 5))
    rimg = np.zeros(a.shape + (4,), np.uint8)
    rimg[..., 0], rimg[..., 1], rimg[..., 2] = color
    rimg[..., 3] = rim
    out.alpha_composite(Image.fromarray(rimg))
    out.alpha_composite(im, (pad, pad))
    return out


def warp_char(im, sx=1.0, sy=1.0, rot=0.0, bend=0.0, anchor=None):
    """Deform a character sprite around its feet.

    sx/sy squash-stretch, rot in degrees, bend = horizontal px offset of the
    top of the sprite (quadratic falloff to the feet) for a jelly sway.
    Returns a new RGBA image with the same size plus margin, and the anchor
    position inside it.
    """
    w, h = im.size
    m = int(max(w, h) * 0.35)
    W, H = w + 2 * m, h + 2 * m
    src = np.zeros((H, W, 4), np.uint8)
    src[m:m + h, m:m + w] = np.asarray(im)
    ax, ay = (W / 2, m + h) if anchor is None else (m + anchor[0], m + anchor[1])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # inverse mapping: output -> source
    dx = xx - ax
    dy = yy - ay
    r = math.radians(-rot)
    c, s = math.cos(r), math.sin(r)
    rx = c * dx - s * dy
    ry = s * dx + c * dy
    hn = np.clip(-ry / max(1.0, h * sy), 0, 1.4)
    rx = rx - bend * hn * hn
    srcx = rx / sx + ax
    srcy = ry / sy + ay
    out = cv2.remap(src, srcx, srcy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(out), (ax, ay)


def place(canvas, im, x, y, anchor="bottom"):
    """Paste RGBA `im` so that its anchor point lands on (x, y)."""
    if anchor == "bottom":
        canvas.alpha_composite(im, (int(round(x - im.width / 2)), int(round(y - im.height))))
    elif anchor == "center":
        canvas.alpha_composite(im, (int(round(x - im.width / 2)), int(round(y - im.height / 2))))
    else:
        canvas.alpha_composite(im, (int(round(x)), int(round(y))))


def place_clipped(canvas, im, ox, oy):
    """alpha_composite that tolerates negative / out-of-bounds offsets."""
    ox, oy = int(round(ox)), int(round(oy))
    x0, y0 = max(0, -ox), max(0, -oy)
    x1, y1 = min(im.width, canvas.width - ox), min(im.height, canvas.height - oy)
    if x1 <= x0 or y1 <= y0:
        return
    canvas.alpha_composite(im.crop((x0, y0, x1, y1)), (ox + x0, oy + y0))


def with_opacity(im, a):
    if a >= 0.999:
        return im
    r = im.copy()
    al = np.asarray(r.getchannel("A")).astype(np.float32) * max(0.0, a)
    r.putalpha(Image.fromarray(al.astype(np.uint8)))
    return r


def rotate_scale(im, angle=0.0, scale=1.0):
    if scale != 1.0:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    return im


# ---- brand lettering --------------------------------------------------------
def _glyph(ch, size, stroke, depth):
    """One glyph in SLL style: white face, blue gradient outline, navy extrude."""
    f = font(size)
    bbox = f.getbbox(ch, stroke_width=stroke)
    w = bbox[2] - bbox[0] + 2 * stroke + 4
    h = bbox[3] - bbox[1] + 2 * stroke + 4 + depth
    org = (-bbox[0] + stroke + 2, -bbox[1] + stroke + 2)
    # outline mask
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text(org, ch, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
    face = Image.new("L", (w, h), 0)
    ImageDraw.Draw(face).text(org, ch, font=f, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # extrude (navy)
    nav = Image.new("RGBA", (w, h), NAVY + (255,))
    for d in range(depth, 0, -1):
        out.paste(nav, (0, d), m)
    # outline gradient
    grad = np.zeros((h, w, 4), np.uint8)
    t = np.linspace(0, 1, h)[:, None]
    for k in range(3):
        grad[..., k] = (BLUE_L[k] * (1 - t) + BLUE_D[k] * t).astype(np.uint8)
    grad[..., 3] = 255
    out.paste(Image.fromarray(grad), (0, 0), m)
    # white face with a soft sky tint at the bottom (separate layer so that
    # neighbouring letters' outlines never cover a face when they overlap)
    fg = np.zeros((h, w, 4), np.uint8)
    for k in range(3):
        fg[..., k] = (255 * (1 - 0.18 * t) + SKY[k] * 0.18 * t).astype(np.uint8)
    fg[..., 3] = 255
    front = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    front.paste(Image.fromarray(fg), (0, 0), face)
    return (out, front), org


class Lettering:
    """A line (or lines) of text built from separately animatable glyphs."""

    def __init__(self, lines, size=64, stroke=None, depth=None, max_w=480, gap=0.84):
        if isinstance(lines, str):
            lines = [lines]
        # Uzbek oʻ/gʻ (U+02BB) and tutuq (U+02BC) have very wide advances in
        # Nunito; the visually identical U+2018/U+2019 sit tight to the letter.
        lines = [l.replace("\u02bb", "\u2018").replace("\u02bc", "\u2019") for l in lines]
        self.items = []  # (glyph_img, cx, cy, line_idx, char_idx_global)
        size0 = size
        # shrink to fit width
        while True:
            f = font(size)
            widths = [f.getlength(l) for l in lines]
            st = stroke if stroke is not None else max(4, round(size * 0.13))
            if max(widths) + 2 * st <= max_w or size <= 18:
                break
            size -= 2
        self.size = size
        st = stroke if stroke is not None else max(4, round(size * 0.13))
        dp = depth if depth is not None else max(2, round(size * 0.08))
        f = font(size)
        asc, desc = f.getmetrics()
        lh = (asc + desc) * gap
        total_h = lh * len(lines)
        gi = 0
        marks = "\u02bb\u02bc\u2018\u2019'"
        for li, line in enumerate(lines):
            lw = f.getlength(line)
            x0 = -lw / 2
            cy = -total_h / 2 + lh * li + lh / 2
            # cluster each letter with a following Uzbek apostrophe (oʻ, gʻ, maʼ)
            clusters, ci = [], 0
            while ci < len(line):
                j = ci + 1
                while j < len(line) and line[j] in marks:
                    j += 1
                clusters.append((ci, line[ci:j]))
                ci = j
            for ci, ch in clusters:
                if ch == " ":
                    gi += 1
                    continue
                g, org = _glyph(ch, size, st, dp)
                adv_x = x0 + f.getlength(line[:ci])
                cw = f.getlength(ch)
                gx = adv_x + cw / 2
                self.items.append(dict(img=g, org=org, x=adv_x, y=cy - (asc + desc) / 2, cx=gx, cy=cy, line=li, idx=gi, ch=ch))
                gi += 1
        self.n = gi
        self.w = max(widths) + 2 * st
        self.h = total_h + dp

    def draw(self, canvas, cx, cy, fn=None, scale=1.0, rot=0.0):
        """fn(item) -> dict(dx, dy, s, r, a) per-glyph animation."""
        back = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        front = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        for it in self.items:
            p = fn(it) if fn else {}
            dx, dy = p.get("dx", 0), p.get("dy", 0)
            s, r, a = p.get("s", 1.0), p.get("r", 0.0), p.get("a", 1.0)
            if a <= 0.01 or s <= 0.02:
                continue
            gb, gf = it["img"]
            ox, oy = it["org"]
            # glyph pivot = centre of its bitmap
            gx = cx + (it["x"] - ox + gb.width / 2) * scale + dx
            gy = cy + (it["y"] - oy + gb.height / 2) * scale + dy
            if rot:
                rr = math.radians(-rot)
                vx, vy = gx - cx, gy - cy
                gx = cx + vx * math.cos(rr) - vy * math.sin(rr)
                gy = cy + vx * math.sin(rr) + vy * math.cos(rr)
            for src, dst in ((gb, back), (gf, front)):
                gg = with_opacity(rotate_scale(src, r + rot, s * scale), a)
                place_clipped(dst, gg, gx - gg.width / 2, gy - gg.height / 2)
        canvas.alpha_composite(back)
        canvas.alpha_composite(front)


# ---- vector FX (drawn supersampled) -----------------------------------------
class FX:
    def __init__(self):
        self.img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def P(self, *pts):
        return [(x * SS, y * SS) for x, y in pts]

    def circle(self, x, y, r, fill, outline=None, width=0):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=fill,
                       outline=outline, width=int(width * SS))

    def poly(self, pts, fill, outline=None, width=0):
        self.d.polygon(self.P(*pts), fill=fill, outline=outline, width=int(width * SS) if width else 0)

    def line(self, pts, fill, width):
        self.d.line(self.P(*pts), fill=fill, width=int(width * SS), joint="curve")
        for (x, y) in (pts[0], pts[-1]):
            self.circle(x, y, width / 2, fill)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=None, width=0):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, fill=fill,
                                 outline=outline, width=int(width * SS))

    def arc(self, x, y, r, a0, a1, fill, width):
        self.d.arc([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], a0, a1, fill=fill, width=int(width * SS))

    def sparkle(self, x, y, r, fill, rot=0.0):
        pts = []
        for k in range(8):
            ang = math.radians(rot + k * 45)
            rr = r if k % 2 == 0 else r * 0.28
            pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
        self.poly(pts, fill)

    def star5(self, x, y, r, fill, rot=0.0, outline=None, width=0):
        pts = []
        for k in range(10):
            ang = math.radians(rot - 90 + k * 36)
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
        self.poly(pts, fill, outline, width)

    def heart(self, x, y, r, fill, rot=0.0, outline=None, width=0):
        pts = []
        for k in range(48):
            t = 2 * math.pi * k / 48
            hx = 16 * math.sin(t) ** 3
            hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            a = math.radians(rot)
            px, py = hx * r / 16, hy * r / 16
            pts.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
        self.poly(pts, fill, outline, width)

    def plane(self, x, y, s, fill, rot=0.0):
        """Simple airliner silhouette pointing right, centre (x, y), length 2*s."""
        base = [(1.0, 0.0), (0.82, -0.07), (0.2, -0.09), (-0.05, -0.62), (-0.2, -0.62), (-0.02, -0.1),
                (-0.62, -0.1), (-0.78, -0.33), (-0.9, -0.33), (-0.82, -0.02),
                (-0.82, 0.02), (-0.9, 0.33), (-0.78, 0.33), (-0.62, 0.1), (-0.02, 0.1),
                (-0.2, 0.62), (-0.05, 0.62), (0.2, 0.09), (0.82, 0.07)]
        a = math.radians(rot)
        pts = [(x + s * (px * math.cos(a) - py * math.sin(a)), y + s * (px * math.sin(a) + py * math.cos(a))) for px, py in base]
        self.poly(pts, fill)

    def cloud(self, x, y, s, fill):
        for (cx, cy, r) in [(-0.55, 0.1, 0.38), (-0.1, -0.15, 0.5), (0.45, 0.05, 0.4), (0.05, 0.2, 0.42)]:
            self.circle(x + cx * s, y + cy * s, r * s, fill)

    def done(self, blur=0):
        im = self.img.resize((SIZE, SIZE), Image.LANCZOS)
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        return im


def rays(cx, cy, n, r0, r1, rot, color, alpha=70, width_deg=9):
    fx = FX()
    for k in range(n):
        a0 = math.radians(rot + k * 360 / n - width_deg / 2)
        a1 = math.radians(rot + k * 360 / n + width_deg / 2)
        fx.poly([(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
                 (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))],
                color + (alpha,))
    im = fx.done(blur=1.2)
    # radial fade
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r1
    fade = np.clip(1.15 - d, 0, 1)
    a = np.asarray(im.getchannel("A")).astype(np.float32) * fade
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def glow(cx, cy, r, color, alpha=120):
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 2 * alpha
    im = np.zeros((SIZE, SIZE, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2] = color
    im[..., 3] = a.astype(np.uint8)
    return Image.fromarray(im)


# ---- brand badge ------------------------------------------------------------
_badge = None


def sll_badge(h=30):
    global _badge
    if _badge is None or _badge.height != h + 8:
        logo = load_rgba(os.path.join(ASSETS, "brand", "logo_sll_white.png"))
        logo = fit_h(logo, h - 12)
        w = logo.width + 26
        fx = Image.new("RGBA", ((w + 8) * SS, (h + 8) * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        d.rounded_rectangle([0, 0, (w + 8) * SS - 1, (h + 8) * SS - 1], radius=(h + 8) * SS // 2, fill=WHITE + (255,))
        d.rounded_rectangle([4 * SS, 4 * SS, (w + 4) * SS, (h + 4) * SS], radius=h * SS // 2, fill=BLUE + (255,))
        b = fx.resize((w + 8, h + 8), Image.LANCZOS)
        b.alpha_composite(logo, (4 + 13, 4 + 6))
        _badge = b
    return _badge


# ---- confetti / particles ---------------------------------------------------
def make_particles(n, seed, area=(0, 0, SIZE, SIZE)):
    rnd = random.Random(seed)
    ps = []
    for _ in range(n):
        ps.append(dict(x=rnd.uniform(area[0], area[2]), y=rnd.uniform(area[1], area[3]), ph=rnd.random(),
                       sp=rnd.choice([1, 1, 2]), r=rnd.uniform(0.6, 1.0), rot=rnd.uniform(0, 360),
                       spin=rnd.choice([-1, 1]) * rnd.uniform(0.5, 2), c=rnd.random(), k=rnd.random()))
    return ps


# ---- encoding ---------------------------------------------------------------
def encode_webm(frame_dir, out_path, max_kb=248):
    """Encode PNG frames to a Telegram video sticker: WEBM, VP9 + alpha, no audio, <= 256 KB.

    Two-pass VBR aimed just under the size cap gives the best quality the
    limit allows: the bitrate is re-aimed until the muxed file lands in
    [0.85, 1.0] x max_kb, and the best file under the cap is kept.
    """
    dur = NFRAMES / FPS
    kbps = int(max_kb * 8 * 1.024 / dur * 0.5)   # alpha plane roughly doubles the payload
    log = os.path.join(frame_dir, "pass")
    src = ["-framerate", str(FPS), "-i", os.path.join(frame_dir, "%03d.png")]  # dir holds exactly NFRAMES frames
    tmp = os.path.join(frame_dir, "encode.webm")
    best = None  # (kb, kbps)
    for _ in range(5):
        common = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "%dk" % kbps,
                  "-maxrate", "%dk" % int(kbps * 1.5), "-minrate", "%dk" % int(kbps * 0.3),
                  "-deadline", "good", "-row-mt", "1", "-an", "-passlogfile", log]
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + src + common + ["-pass", "1", "-cpu-used", "4", "-f", "null", os.devnull], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + src + common +
                       ["-pass", "2", "-cpu-used", "1", "-f", "webm",
                        "-metadata:s:v:0", "alpha_mode=1", tmp], check=True)
        kb = os.path.getsize(tmp) / 1024
        if kb <= max_kb and (best is None or kb > best[0]):
            best = (kb, kbps)
            os.replace(tmp, out_path)
        if 0.85 * max_kb <= kb <= max_kb:
            break
        kbps = int(kbps * (max_kb * 0.94) / kb)
    if os.path.exists(tmp):
        os.remove(tmp)
    if best is None:
        raise RuntimeError("could not fit %s under %d KB" % (out_path, max_kb))
    return best[1], best[0]


def encode_preview_png(frame, out_path, size=512):
    frame.save(out_path)
