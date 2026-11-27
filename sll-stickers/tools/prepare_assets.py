"""Turn raw BiRefNet cut-outs into the compact assets the sticker builder uses.

python prepare_assets.py video <cut_frames_dir>   -> assets/video_cut/fNNN.webp (used ranges only)
python prepare_assets.py poses <cut_poses_dir>    -> assets/poses/<name>.webp

Background removal itself was done with rembg + BiRefNet (birefnet-general-lite):
  rembg session "birefnet-general-lite", post_process_mask=False
on the source video frames (crop 0,180,720,1220) and on the ElevenLabs pose renders.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RANGES = [(15, 49), (57, 112), (117, 146), (149, 187)]   # frames used by stickers 01-05, 25


def clean_alpha(im, lo=10):
    a = np.asarray(im.getchannel("A")).astype(np.int16)
    a[a < lo] = 0
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


def video(src):
    out = os.path.join(ROOT, "assets", "video_cut")
    if os.path.islink(out):
        os.unlink(out)
    os.makedirs(out, exist_ok=True)
    frames = [k for a, b in RANGES for k in range(a, b + 1)]
    ims = {k: clean_alpha(Image.open(os.path.join(src, "f%03d.png" % k)).convert("RGBA")) for k in frames}
    bbs = [im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox() for im in ims.values()]
    box = (max(0, min(b[0] for b in bbs) - 4), max(0, min(b[1] for b in bbs) - 4),
           max(b[2] for b in bbs) + 4, max(b[3] for b in bbs) + 4)
    s = 520 / (box[3] - box[1])
    for k, im in ims.items():
        c = im.crop(box)
        c = c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS)
        c.save(os.path.join(out, "f%03d.webp" % k), quality=92, method=6)
    print("video frames:", len(ims), "box", box)


def poses(src):
    out = os.path.join(ROOT, "assets", "poses")
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, "p*.png"))):
        im = clean_alpha(Image.open(f).convert("RGBA"))
        bb = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        im = im.crop((max(0, bb[0] - 4), max(0, bb[1] - 4), min(im.width, bb[2] + 4), min(im.height, bb[3] + 4)))
        if im.height > 760:
            s = 760 / im.height
            im = im.resize((round(im.width * s), 760), Image.LANCZOS)
        name = os.path.splitext(os.path.basename(f))[0]
        im.save(os.path.join(out, name + ".webp"), quality=92, method=6)
        print(name, im.size)


if __name__ == "__main__":
    {"video": video, "poses": poses}[sys.argv[1]](sys.argv[2])
