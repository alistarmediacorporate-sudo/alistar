"""Review helpers for the sticker pack.

python preview.py sheet [ids...]   -> preview/_qa_sheet.png  (4 frames per sticker, dark + light chat bg)
python preview.py grid             -> preview/pack_preview.mp4 + pack_preview.png (all stickers animated in a grid)
"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ST = os.path.join(ROOT, "stickers")
PV = os.path.join(ROOT, "preview")
DARK = (14, 22, 33, 255)       # Telegram dark chat
LIGHT = (214, 226, 238, 255)   # light chat wallpaper tone


def decode(path, outdir):
    """Decode a VP9-alpha WEBM to RGBA PNG frames (libvpx decoder keeps alpha)."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", path, os.path.join(outdir, "%03d.png")],
                   check=True)
    return sorted(glob.glob(os.path.join(outdir, "*.png")))


def sheet(ids):
    files = sorted(f for f in glob.glob(os.path.join(ST, "*.webm")) if not f.endswith(".tmp.webm") and not os.path.basename(f).startswith("_"))
    if ids:
        files = [f for f in files if any(os.path.basename(f).startswith(i) for i in ids)]
    T = 192
    picks = (0, 22, 44, 66)
    rows = []
    for f in files:
        with tempfile.TemporaryDirectory() as d:
            fr = decode(f, d)
            row = Image.new("RGBA", (T * len(picks) * 2, T + 18), (255, 255, 255, 255))
            for j, bg in enumerate((DARK, LIGHT)):
                for k, p in enumerate(picks):
                    im = Image.open(fr[min(p, len(fr) - 1)]).convert("RGBA").resize((T, T), Image.LANCZOS)
                    b = Image.new("RGBA", (T, T), bg)
                    b.alpha_composite(im)
                    row.paste(b, ((j * len(picks) + k) * T, 18))
            ImageDraw.Draw(row).text((4, 2), os.path.basename(f) + "  %.0f KB" % (os.path.getsize(f) / 1024), fill=(0, 0, 0))
            rows.append(row)
    out = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), "white")
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    path = os.path.join(PV, "_qa_sheet.png")
    out.save(path)
    print(path)


def grid():
    files = sorted(f for f in glob.glob(os.path.join(ST, "*.webm")) if not f.endswith(".tmp.webm") and not os.path.basename(f).startswith("_"))
    cols = 5
    T = 256
    rows = (len(files) + cols - 1) // cols
    W, H = cols * T, rows * T
    with tempfile.TemporaryDirectory() as d:
        decoded = []
        for i, f in enumerate(files):
            sub = os.path.join(d, "s%02d" % i)
            os.makedirs(sub)
            decoded.append(decode(f, sub))
        n = max(len(x) for x in decoded)
        og = os.path.join(d, "grid")
        os.makedirs(og)
        for t in range(n):
            canvas = Image.new("RGBA", (W, H), DARK)
            for i, fr in enumerate(decoded):
                im = Image.open(fr[t % len(fr)]).convert("RGBA").resize((T, T), Image.LANCZOS)
                canvas.alpha_composite(im, ((i % cols) * T, (i // cols) * T))
            canvas.convert("RGB").save(os.path.join(og, "%03d.png" % t))
            if t == 0:
                canvas.convert("RGB").save(os.path.join(PV, "pack_preview.png"))
        out = os.path.join(PV, "pack_preview.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "3", "-framerate", "30", "-i",
                        os.path.join(og, "%03d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                        "-movflags", "+faststart", out], check=True)
        print(out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "sheet":
        sheet(sys.argv[2:])
    elif cmd == "grid":
        grid()
