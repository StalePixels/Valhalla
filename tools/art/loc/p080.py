"""Valhalla: gold on gold under a gilded vault, with the tree of the world carved over the windows."""
from fam_halls import *

ARC = [(0, 119), (48, 71), (60, 63), (77, 54), (94, 46), (110, 40), (126, 39), (142, 38), (151, 37), (160, 37)]
FACE = [(0, 103), (40, 63), (49, 55), (56, 49), (76, 40), (96, 32), (128, 20), (160, 16)]
RIM = [(0, 96), (72, 24), (92, 10), (116, 1), (160, -4)]


def draw():
    p = Pic(80)
    arc, face, rim = (np.interp(XL, *zip(*q)).round() for q in (ARC, FACE, RIM))
    boards(p, HONEY, 10, 0.62)
    p.mask(YY < 70, GOLD[3])                                # the field above, behind the tree
    tree(p)
    knot(p, 0, W, 92, GOLD, (4, 1, 0), 20)
    p.rect(0, 68, W, 3, GOLD[4]); p.rect(0, 68, W, 1, GOLD[7]); p.rect(0, 70, W, 1, GOLD[1])
    skirting(p, GOLD, 4)

    a = np.arctan2(XX - 159.5, 150 - YY)                    # the vault
    low = (XL < 40) & (YY >= 79)                            # the wall goes on below the vault
    keep = p.p.copy()
    dark = YY < rim
    p.mask(dark, (1, 0, 0))
    p.mask(dark & (np.abs((a / 0.15) % 1 - 0.5) < 0.12), EBONY[2])
    out = (YY >= rim) & (YY < face)
    k = a / 0.105
    p.mask(out, GOLD[2])
    t = (YY - rim) / np.maximum(face - rim, 1)
    f = np.abs(k - np.floor(k) - 0.5)
    p.mask(out & (t > 0.2) & (t < 0.8) & (f < 0.34), (2, 0, 0))
    p.mask(out & (t > 0.34) & (t < 0.68) & (f < 0.2), GOLD[5])
    p.mask(out & (YY < rim + 2), GOLD[5])
    ring = (YY >= face) & (YY < arc)
    j = np.floor(a / 0.07)
    p.mask(ring, GOLD[5]); p.mask(ring & (j % 2 == 0), GOLD[4])
    p.mask(ring & (np.floor((a + 0.007) / 0.07) != j), GOLD[2])
    p.mask(ring & (YY < face + 2), GOLD[7]); p.mask(ring & (YY >= arc - 3), GOLD[6])
    p.mask((YY >= arc) & (YY < arc + 2), GOLD[0])
    shade(p, (YY >= arc + 2) & (YY < arc + 4))

    p.p[low] = keep[low]
    shade(p, low & (XL + YY < 122))

    pillars(p, 12, 78, 16, HONEY, GOLD, (100, 112), kind=2)
    for s in (0, 1):                                        # the stones that carry the vault
        q = lambda x, y, w, h, c: p.rect(W - x - w if s else x, y, w, h, c)
        q(4, 71, 36, 8, GOLD[4]); q(4, 71, 36, 2, GOLD[7]); q(4, 77, 36, 2, GOLD[2])
        for x in range(8, 38, 6):
            q(x, 74, 3, 2, (5, 0, 0))
        for i in range(8):
            q(40, 72 + i, 7 - i, 1, GOLD[0]); q(8, 79 + i, 32 - i, 1, GOLD[3 if i % 4 else 6])
            q(39 - i, 79 + i, 1, 1, GOLD[0])
    for x in (67, 140, 181, 246):
        torch(p, x, 86, GILT, 19)
    for x, w, m in ((95, 26, 'tree'), (149, 23, 'sun'), (205, 15, 'knot')):
        cloth(p, x, 77, w, 40, RED, GOLD[7], m, 1, GOLD)
    for c in (6, 12, 20, 24):
        panes(p, c, GOLD, [(4, 5, 7), (7, 5, 5), (7, 6, 3), (7, 7, 6)], (3, 0, 0))
    door(p, 4, CHALK, EBONY, lattice=True)
    door(p, 28, CHALK, EBONY, horns=True)
    flags(p, CHALK, 160, 32, lo=0.6)
    return tidy(p)


def tree(p):
    """The tree of the world in relief: a trunk, boughs in curves, and leaves of bright gold."""
    def bough(x, y, dx, dy, n, t):
        for i in range(n):
            s = i / n
            for sg in (-1, 1):
                a, b = int(160 + sg * (x + dx * s)), int(y - dy * np.sin(s * 2.2))
                w = max(int(t * (1 - s)), 1)
                p.rect(a, b, 2, w + 1, GOLD[6]); p.rect(a, b + w + 1, 2, 1, GOLD[1])
    for dx, y, dy in ((78, 64, 10), (60, 60, 14), (38, 56, 14)):
        bough(2, y, dx, dy, dx, 3)
    for y in range(44, 68):
        w = 3 + max(y - 60, 0) // 2
        p.rect(160 - w, y, 2 * w, 1, GOLD[5]); p.rect(160 - w, y, 1, 1, GOLD[7]); p.rect(159 + w, y, 1, 1, GOLD[1])
    for x, y, r in ((82, 62, 3), (72, 58, 4), (60, 53, 4), (50, 60, 3), (46, 50, 4), (34, 57, 3), (36, 47, 4), (22, 50, 4), (24, 60, 3), (12, 46, 4), (0, 44, 5)):
        for sg in (-1, 1) if x else (1,):                   # leaves in round heads
            c = 160 + sg * x - (sg < 0)
            d = np.hypot((XX - c) / 1.3, YY - y)
            p.mask(d < r + 0.9, GOLD[1]); p.mask(d < r, GOLD[4])
            p.mask(np.hypot((XX - c + 1) / 1.3, YY - y + 1) < r - 0.9, GOLD[6])
            p.mask(np.hypot((XX - c + 2) / 1.3, YY - y + 1.6) < r - 2.2, GOLD[7])
