#!/usr/bin/env python3
"""Draws the pictures of the locations into art/loc/NNN.png and checks them.

    draw.py [LOCATION ...]      all of them, or these
    draw.py --sheet OUT.png LOCATION ...
        a sheet to look at: the original's drawing above, ours below, 3 times
        larger, with a mark at every fourth column. The original's drawings are
        screens of the original in build/art/ref/, which git does not have.

A location is tools/art/loc/pNNN.py with a function draw() that returns a Pic."""
import importlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(HERE, 'loc')]
import numpy as np
from PIL import Image

OUT, REF = os.path.join(TOP, 'art', 'loc'), os.path.join(TOP, 'build', 'art', 'ref')
KEYED = 0xE3


def finish(q):
    """The palette picture: at most 255 colours, index 227 is free."""
    if q.shape != (168, 320, 3) or q.min() < 0 or q.max() > 7:
        raise SystemExit('the picture must be 168 rows of 320 colours, each 0 to 7')
    if ((q == (7, 0, 6)).all(2) | (q == (7, 0, 7)).all(2)).any():
        raise SystemExit('the colours 706 and 707 are the transparent one')
    code = q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]
    used = np.unique(code)
    if len(used) > 255:
        raise SystemExit(f'{len(used)} colours, 255 at most')
    slot = np.array([i for i in range(256) if i != KEYED][:len(used)])
    index = np.zeros(512, np.uint8)
    index[used] = slot
    im = Image.fromarray(index[code], 'P')
    pal = np.zeros((256, 3), int)
    pal[slot] = np.stack([used >> 6, used >> 3 & 7, used & 7], 1)
    im.putpalette(np.rint(pal * 255 / 7).astype(np.uint8).tobytes())
    return im


def one(h):
    im = finish(np.asarray(importlib.import_module(f'p{h:03}').draw().p))
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, f'{h:03}.png'))
    a = np.asarray(im).astype(int)
    p = np.pad(a, 1, constant_values=-1)
    alone = np.ones(a.shape, bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                alone &= p[1 + dy:169 + dy, 1 + dx:321 + dx] != a
    c = (a[:-1, :-1] == a[1:, 1:]) & (a[1:, :-1] == a[:-1, 1:]) & (a[:-1, :-1] != a[1:, :-1])
    chk = int((c[:, :-1] & c[:, 1:]).sum() + (c[:-1] & c[1:]).sum())
    return f'{h:03}: {len(np.unique(a))} colours, {int(alone.sum())} single pixels, {chk} checkerboard'


def sheet(out, hs):
    s, w = 3, 320 * 3
    im = Image.new('RGB', (w * len(hs) + 8 * (len(hs) - 1), (136 + 168) * s + 22), (70, 0, 70))
    for n, h in enumerate(hs):
        x = n * (w + 8)
        r = os.path.join(REF, f'{h:03}.png')
        if os.path.exists(r):
            im.paste(Image.open(r).resize((256 * s, 136 * s), 0), (x + 32 * s, 0))
        im.paste(Image.open(os.path.join(OUT, f'{h:03}.png')).convert('RGB').resize((w, 168 * s), 0), (x, 136 * s + 22))
        for c in range(0, 33, 4):
            im.paste((255, 255, 0), (x + (32 + c * 8) * s, 136 * s + 4, x + (32 + c * 8) * s + 2, 136 * s + 18))
    im.save(out)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--sheet']:
        sheet(args[1], [int(x) for x in args[2:]])
    else:
        hs = [int(x) for x in args] or [h for h in range(1, 82) if os.path.exists(os.path.join(HERE, 'loc', f'p{h:03}.py'))]
        with ProcessPoolExecutor(4) as ex:
            for line in ex.map(one, hs):
                print(line)
