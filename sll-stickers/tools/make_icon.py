"""Pack icon for @Stickers: 100x100 WEBM (VP9+alpha), <= 3 s, <= 32 KB."""
import math
import os
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stk  # noqa: E402

S = 100
SS = 4
TAU = 2 * math.pi


def main():
    pose = Image.open(os.path.join(stk.ASSETS, "poses", "p09_box.webp")).convert("RGBA")
    # head = top part of the pose
    head = pose.crop((0, 0, pose.width, int(pose.height * 0.44)))
    head = stk.trim(head)
    head = stk.fit_h(head, 300)
    head = stk.sticker_outline(head, 10, shadow=False)
    tmp = tempfile.mkdtemp(prefix="icon_")
    try:
        for i in range(stk.NFRAMES):
            u = i / stk.NFRAMES
            big = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
            d = ImageDraw.Draw(big)
            r = S * SS // 2 - 6
            c = S * SS // 2
            d.ellipse([c - r, c - r, c + r, c + r], fill=stk.WHITE + (255,))
            # blue gradient disc
            g = np.zeros((S * SS, S * SS, 4), np.uint8)
            t = np.linspace(0, 1, S * SS)[:, None]
            for k in range(3):
                g[..., k] = (stk.BLUE_L[k] * (1 - t) + stk.BLUE_D[k] * t).astype(np.uint8)
            g[..., 3] = 255
            m = Image.new("L", big.size, 0)
            ImageDraw.Draw(m).ellipse([c - r + 14, c - r + 14, c + r - 14, c + r - 14], fill=255)
            big.paste(Image.fromarray(g), (0, 0), m)
            # bobbing head, clipped to the disc at the bottom
            bob = -10 * abs(math.sin(TAU * u * 2))
            tilt = 6 * math.sin(TAU * u)
            h = head.rotate(tilt, resample=Image.BICUBIC, expand=True)
            hl = Image.new("RGBA", big.size, (0, 0, 0, 0))
            hl.alpha_composite(h, ((big.width - h.width) // 2, int(big.height - h.height - 18 + bob)))
            clip = Image.new("L", big.size, 0)
            ImageDraw.Draw(clip).ellipse([c - r, c - r, c + r, c + r], fill=255)
            ImageDraw.Draw(clip).rectangle([0, 0, big.width, c], fill=255)   # head may pop out of the top
            a = np.minimum(np.asarray(hl.getchannel("A")), np.asarray(clip))
            hl.putalpha(Image.fromarray(a))
            big.alpha_composite(hl)
            im = big.resize((S, S), Image.LANCZOS)
            im.save(os.path.join(tmp, "%03d.png" % i))
        out = os.path.join(stk.ROOT, "stickers", "_pack_icon.webm")
        kbps, kb = stk.encode_webm(tmp, out, max_kb=30)
        shutil.copy(os.path.join(tmp, "000.png"), os.path.join(stk.ROOT, "preview", "_pack_icon.png"))
        print("icon", kbps, "kbps", round(kb, 1), "KB")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
