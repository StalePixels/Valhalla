"""Castles, huts, doors and windows, in cells of the game."""
import numpy as np
from pix import W, H, X0, Y0, XX, YY, ramp

STONE = {
    2: ramp((0, 0, 0), (1, 1, 1), (2, 1, 2), (3, 2, 2), (5, 2, 1), n=7),
    48: ramp((2, 1, 0), (4, 3, 1), (6, 5, 2), (7, 6, 4), n=8),
    56: ramp((1, 1, 2), (3, 3, 4), (5, 5, 5), (7, 7, 7), n=8),
}
WOOD = ramp((1, 0, 0), (2, 1, 0), (4, 2, 0), (5, 4, 1), (6, 5, 3), n=8)
IRON = ramp((0, 0, 1), (1, 1, 2), (3, 3, 4), (5, 6, 6), n=6)
THATCH = ramp((2, 1, 0), (4, 3, 0), (6, 5, 1), (7, 6, 3), n=7)
TURF = ramp((0, 1, 0), (1, 3, 0), (3, 5, 1), (5, 6, 2), n=7)
SLATE = ramp((0, 0, 2), (1, 1, 3), (2, 3, 5), (4, 5, 6), n=7)
CHAR = ramp((0, 0, 0), (1, 0, 0), (2, 1, 1), (3, 2, 2), n=6)
PLASTER = {48: ramp((4, 3, 1), (6, 5, 2), (7, 6, 4), n=5), 56: ramp((4, 4, 4), (6, 6, 5), (7, 7, 6), n=5)}


def stones(p, x, y, w, h, rp, shade=True, bh=5):
    """A wall of cut stone, lit from the left."""
    for row in range((h + bh - 1) // bh):
        at = -int(p.r.randint(3, 9))
        while at < w:
            bw = int(p.r.randint(6, 12))
            t = p.r.uniform(-0.13, 0.13)
            for j in range(bh):
                yy = y + row * bh + j
                if yy >= y + h:
                    break
                for i in range(max(at, 0), min(at + bw, w)):
                    f = i / max(w - 1, 1)
                    v = 0.66 + t - (0.42 * max(f - 0.45, 0) / 0.55 if shade else 0) + (0.12 if f < 0.08 else 0)
                    if j == 0:
                        v += 0.1
                    if j == bh - 1 or i == at + bw - 1:
                        v -= 0.24
                    p.put(x + i, yy, rp[int(np.clip(v, 0, 0.99) * len(rp))])
            at += bw


def tower(p, t, hue):
    row, col, h, w = t[:4]
    rp = STONE[hue]
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    stones(p, x, y, pw, ph, rp)
    p.rect(x + pw, y + 4, 1, ph - 4, rp[0])
    for k in range(pw):                     # the foot of the wall
        d = 2 + (k * 7 % 5) // 2
        for j in range(d):
            p.put(x + k, y + ph - 1 - j, rp[1 + (k + j) % 2])


def battle(p, b, hue):
    row, col, n, out = b
    rp = STONE[hue]
    x, y, w = X0 + col * 8, Y0 + row * 8, (2 * n + 1) * 8
    top = 8
    stones(p, x, y + top, w, 8, rp, bh=4)
    for k in range(n + 1):
        stones(p, x + 16 * k, y, 8, top + 1, rp, shade=False, bh=4)
        p.rect(x + 16 * k, y, 8, 1, rp[-1])
        p.rect(x + 16 * k + 7, y + 1, 1, top - 1, rp[1])
        if k < n:
            p.rect(x + 16 * k + 8, y + top, 8, 1, rp[-1])
    if out:                                 # corbels under the crown
        p.rect(x + 2, y + 16, w - 4, 1, rp[0])
        for k in range(4, w - 6, 6):
            p.rect(x + k, y + 16, 3, 3, rp[3])
            p.put(x + k + 2, y + 18, rp[1])
        for j in range(4):
            for i in range(6, w - 8):
                if (i - 4) % 6 > 2:
                    p.put(x + i, y + 17 + j, rp[1] if j < 2 else rp[2])


def arch(w, h, sharp=False):
    """True inside an arch of w by h."""
    m = np.zeros((h, w), bool)
    r = w / 2
    for j in range(h):
        for i in range(w):
            u = abs(i + 0.5 - r)
            k = (r - u) * (1.5 if sharp else 0) if sharp else r - np.sqrt(max(r * r - u * u, 0))
            m[j, i] = j >= (r * 1.5 - k if sharp else k)
    return m


def window(p, col, row, h, hue, lit):
    rp = STONE[hue]
    x, y = X0 + col * 8, Y0 + row * 8
    w, hh = 6, h * 8 - 2
    m = arch(w, hh)
    p.rect(x, y + hh, 8, 1, rp[-1])
    for j in range(-1, hh):
        for i in range(-1, w + 1):
            inside = 0 <= i < w and j >= 0 and m[j, i]
            near = any(0 <= i + a < w and 0 <= j + b < hh and m[j + b, i + a] for a, b in ((1, 0), (-1, 0), (0, 1)))
            if inside:
                if lit:
                    c = (7, 7, 3) if 2 <= i <= 3 and j > hh // 3 else (7, 5, 0) if 1 <= i <= 4 else (6, 3, 0)
                else:
                    c = (0, 0, 1) if i < 4 else (1, 1, 3)
                if hh > 8 and (i == 3 or j == hh // 2):
                    c = (1, 0, 0)
                p.put(x + 1 + i, y + j, c)
            elif near:
                p.put(x + 1 + i, y + j, rp[-1] if i < w // 2 else rp[2])


def gate(p, col, kind, hue):
    rp = STONE[hue]
    x, y, w, h = X0 + col * 8, Y0 + 80, 16, 16
    m = arch(w, h, kind == 2)
    for j in range(-3, h):
        for i in range(-3, w + 3):
            if not (0 <= i < w and 0 <= j < h and m[j, i]):
                near = any(0 <= i + a < w and 0 <= j + b < h and m[j + b, i + a]
                           for a in range(-2, 3) for b in range(0, 3))
                if near:
                    v = len(rp) - 1 if i < 8 else len(rp) - 3
                    p.put(x + i, y + j, rp[v - 2 * ((i + 40) // 3 + (j + 40) // 3 & 1)])
    for j in range(h):
        for i in range(w):
            if not m[j, i]:
                continue
            if kind == 3:                   # a portcullis
                bar = i % 4 == 1 or j % 4 == 2
                c = IRON[4 if i % 4 == 1 else 3] if bar else (0, 0, 0) if j < 10 else (1, 0, 0) if hue == 2 else (0, 0, 1)
                if i % 4 == 2 and not j % 4 == 2:
                    c = IRON[1]
            else:
                c = WOOD[(5, 4, 4, 1)[i % 4]]
                if j % 6 == 4:
                    c = IRON[3 if i % 4 else 5]
                if kind == 2 and i in (7, 8):
                    c = WOOD[0]
                if (i, j) in ((5, 9), (10, 9)) if kind == 2 else (i, j) == (12, 9):
                    c = (7, 6, 1)
            p.put(x + i, y + j, c)
    for k in range(2):                      # the step
        p.rect(x - 2 + k, y + h - k, w + 4 - 2 * k, 1, rp[4 - k])


def door(p, col, stone=None):
    """A small door of one column by two rows."""
    x, y = X0 + col * 8, Y0 + 80
    frame = stone if stone is not None else WOOD
    p.rect(x - 1, y - 2, 10, 18, frame[2])
    p.rect(x - 1, y - 2, 10, 1, frame[-1])
    p.rect(x - 1, y - 2, 1, 18, frame[-2])
    for j in range(16):
        for i in range(8):
            c = WOOD[(5, 4, 1)[i % 3]]
            if j in (3, 11):
                c = IRON[3]
            p.put(x + i, y + j, c)
    p.put(x + 6, y + 8, (7, 6, 1))


def hut(p, t, realm):
    row, col, h, w, _, colour, roof, rh = t
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    hell = colour == 2
    rh = max(rh, 1) * 8
    wall = CHAR if hell else PLASTER[colour]
    beam = (CHAR[1], CHAR[3]) if hell else (WOOD[2], WOOD[4])
    for j in range(ph - rh + 3):            # the wall
        for i in range(pw):
            v = 0.72 - 0.4 * max(i / pw - 0.6, 0) / 0.4 + 0.12 * ((i * 5 + j * 3) % 7 == 0)
            p.put(x + i, y + ph - 1 - j, wall[int(min(v, 0.99) * len(wall))])
    for i in list(range(0, pw, 16)) + [pw - 2]:
        p.rect(x + i, y + rh - 2, 2, ph - rh + 2, beam[0])
        p.rect(x + i, y + rh - 2, 1, ph - rh + 2, beam[1])
    p.rect(x, y + ph - 2, pw, 2, beam[0])
    rp = CHAR if hell else {1: SLATE, 9: SLATE, 0: THATCH, 8: THATCH, None: TURF}.get(roof, TURF)
    up = rh + 6                             # the roof, a little over the wall
    for j in range(up):
        inset = max(0, (up - j) - rh // 2 - 2)
        for i in range(-3 + inset, pw + 3 - inset):
            v = 0.75 - 0.35 * (i / pw) - 0.22 * (j % 4 == 3) + 0.1 * ((i * 3 + j // 4 * 5) % 5 == 0)
            if j == 0:
                v = 0.95
            if j >= up - 2:
                v = 0.12
            p.put(x + i, y - 5 + j, rp[int(np.clip(v, 0, 0.99) * len(rp))])
    cx = x + pw - 12                        # the chimney
    stones(p, cx, y - 11, 5, 8, STONE[2 if hell else 56], bh=3)
    s = (3, 1, 1) if hell else (6, 6, 6)
    sx = cx + 2
    for k in range(16):
        sx += int(p.r.randint(-1, 2)) if k % 2 else 0
        for q in range(1 + k // 5):
            if (k + q) % 3:
                p.put(sx + q, y - 13 - k, s)
