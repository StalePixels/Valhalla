#!/usr/bin/env python3
"""Colours the loading screen: art/loading/screen.png, from the tape in original/.

The shapes stay as they are. A checkered area becomes one solid tone, the helmet
is steel with a face of bronze, and the letters are gold on a night with northern
lights. This program holds nothing of the original; its result does, so git has
the mask and the palette only:

    tools/masks.py palette loading art/loading/screen.png
    tools/masks.py make loading"""
import os

import numpy as np
from PIL import Image

from pix import ramp

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AT, W, H = 304, 256, 192
STEEL = ramp((0, 0, 1), (1, 1, 3), (3, 4, 5), (5, 6, 7), (7, 7, 7), n=9)
BRONZE = ramp((1, 0, 0), (3, 1, 0), (5, 3, 0), (7, 5, 1), (7, 7, 4), n=9)
GOLD = ramp((7, 7, 4), (7, 6, 0), (6, 3, 0), (4, 1, 0), n=9)
NIGHT = ramp((0, 0, 1), (0, 0, 2), (0, 1, 3), n=5)
LIGHTS = ramp((0, 1, 2), (0, 2, 3), (0, 4, 3), (1, 5, 3), n=5)


def main():
    data = open(os.path.join(ROOT, 'original', 'Valhalla (299).tzx'), 'rb').read()[AT:AT + 6144]
    s = np.zeros((H, W), int)
    for y in range(H):
        row = data[(y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2:][:32]
        s[y] = np.unpackbits(np.frombuffer(row, np.uint8))
    out = np.zeros((H, W, 3), int)
    yy, xx = np.mgrid[0:H, 0:W]

    # the night: flat bands of light that hang from a waving line
    out[:] = NIGHT[np.clip(yy // 34, 0, 2)]
    for k, (base, high) in enumerate(((22, 26), (50, 30))):
        line = base + 9 * np.sin(xx / 31 + k * 2) + 5 * np.sin(xx / 13 + k)
        depth = (yy - line) / high + 0.10 * np.sin(xx / 2.6 + k)
        for i in range(5):
            out[(depth > i * 0.2) & (depth < 1)] = LIGHTS[4 - i]
    for i in range(70):                                     # stars
        x, y = (i * 97 + 13) % W, (i * 61 + 7) % 104
        out[y, x] = (6, 6, 7) if i % 4 else (7, 7, 5)

    # what is outside the helmet
    outside = np.zeros((H, W), bool)
    todo = [(0, 0)]
    while todo:
        y, x = todo.pop()
        if 0 <= y < H and 0 <= x < W and not outside[y, x] and not s[y, x]:
            outside[y, x] = True
            todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]

    p = np.pad(s, 1)
    near = sum(p[1 + a:H + 1 + a, 1 + b:W + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
    checker = (s == p[2:, 2:]) & (s == p[:-2, :-2]) & (s != p[1:-1, 2:]) & (s != p[2:, 1:-1])
    q = np.pad(checker, 1)
    checker = sum(q[1 + a:H + 1 + a, 1 + b:W + 1 + b].astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 3
    helmet = (xx > 20) & (xx < 92) & (yy < 92) & ~outside
    face = helmet & (yy >= 41) & (np.abs(xx - 57) < 19 - np.clip(yy - 66, 0, 30) * 0.55)
    side = np.clip((xx - 24) / 64, 0, 1)                    # the light comes from the right here
    tone = np.where(s == 1, 5.2 + 2.6 * side, 0.8 + 1.4 * side)
    tone = np.where(checker, 3.0 + 1.6 * side, tone)
    tone = np.where((s == 0) & (near > 0.5) & ~checker, 1.6, tone)
    tone = np.where((s == 1) & (near < 0.45) & ~checker, 7.4, tone)
    tone = np.clip(tone - np.clip(yy - 60, 0, 40) * 0.02, 0, 8).round().astype(int)
    out[helmet] = STEEL[tone[helmet]]
    out[face] = BRONZE[tone[face]]
    out[helmet & (xx >= 55) & (xx <= 60) & (yy < 44)] = BRONZE[np.clip(tone + 1, 0, 8)][helmet & (xx >= 55) & (xx <= 60) & (yy < 44)]

    for x0, y0, x1, y1 in ((160, 16, 184, 40), (184, 23, 234, 32), (193, 65, 215, 79)):   # the two names on dark plates
        out[y0:y1, x0:x1] = (1, 0, 1) if y0 < 60 else (0, 0, 1)
    small = (xx > 140) & (yy < 60) & (s == 1)
    out[small] = GOLD[np.clip((yy - 14) // 3, 0, 6)][small]
    small = (xx > 140) & (yy >= 60) & (yy < 96) & (s == 1)
    out[small] = STEEL[np.clip(8 - (yy - 64) // 4, 4, 8)][small]

    big = (yy >= 98) & (s == 1)                             # the letters and their two bars
    letters = big & (yy > 108) & (yy < 178)
    out[big] = (6, 3, 0)
    out[letters] = GOLD[np.clip((yy - 109) // 8, 0, 8)][letters]
    left, above = p[1:-1, :-2], p[:-2, 1:-1]
    right, below = p[1:-1, 2:], p[2:, 1:-1]
    out[big & ((above == 0) | (left == 0))] = (7, 7, 6)
    out[big & ((below == 0) | (right == 0)) & (above == 1)] = (3, 1, 0)
    shade = np.zeros((H, W), bool)
    shade[2:, 2:] = big[:-2, :-2]
    out[shade & (s == 0) & (yy >= 98)] = (0, 0, 0)

    code = out[..., 0] * 64 + out[..., 1] * 8 + out[..., 2]
    used = np.unique(code)
    slots = np.array([i for i in range(256) if i != 227][:len(used)])
    index = np.zeros(512, np.uint8)
    index[used] = slots
    im = Image.fromarray(index[code], 'P')
    pal = np.zeros((256, 3), int)
    pal[slots] = np.stack([used >> 6, used >> 3 & 7, used & 7], 1)
    im.putpalette(np.rint(pal * 255 / 7).astype(np.uint8).tobytes())
    im.save(os.path.join(ROOT, 'art', 'loading', 'screen.png'))
    print(len(used), 'colours')


if __name__ == '__main__':
    main()
