"""The halls with black and red walls. Two roofs, trusses and a vault, each by its own lines.

A roof is the same on both sides of the middle, so its lines are points (u, y): u is the distance
from the middle of the picture, 0 to 160. A wall is a map of stones, one number for each stone."""
import numpy as np
from pix import Pic, W, H, X0, XX, YY, ramp

GROUND = 128                    # the foot of the wall
UU = np.where(XX < 160, 159 - XX, XX - 160)
RIGHT = XX >= 160

WOOD = ramp((1, 0, 0), (3, 0, 0), (5, 1, 0), (7, 3, 1), n=7)
OAK = np.array([(1, 0, 0), (2, 1, 0), (3, 1, 0), (4, 2, 0), (5, 3, 0), (5, 3, 1), (6, 4, 1), (7, 5, 2)])
ASH = ramp((1, 1, 1), (3, 2, 3), (5, 4, 4), (7, 6, 5), n=8)
IRON = ramp((0, 0, 1), (1, 1, 2), (3, 3, 4), (5, 5, 5), n=6)
FLAGS = ramp((1, 1, 1), (2, 2, 3), (5, 4, 4), n=7)


def line(points):
    """y of the line through the points, for each pixel."""
    s = sorted(points)
    return np.interp(UU, [a for a, _ in s], [b for _, b in s])


# ---------------------------------------------------------------- walls
def courses(p, heights, widths):
    """Stones in level courses. heights repeat from the ground up."""
    ids, n, y, k = np.zeros((H, W), int), 1, GROUND, 0
    while y > 0:
        h = heights[k % len(heights)]
        lo, hi = widths[k % len(widths)]
        x = -int(p.r.randint(1, lo))
        while x < W:
            w = int(p.r.randint(lo, hi + 1))
            ids[max(y - h, 0):y, max(x, 0):max(x + w, 0)] = n
            n, x = n + 1, x + w
        y, k = y - h, k + 1
    return ids


def rubble(p, sx, sy):
    """Rough stones that fit together."""
    cx, cy = [], []
    for j in range(-1, GROUND // sy + 2):
        for i in range(-1, W // sx + 2):
            cx.append((i + 0.5 * (j % 2)) * sx + p.r.uniform(-0.3, 0.3) * sx)
            cy.append(j * sy + p.r.uniform(-0.3, 0.3) * sy)
    cx, cy = np.array(cx), np.array(cy)
    d = ((XX[..., None] - cx) / sx) ** 2 + ((YY[..., None] - cy) / sy) ** 2
    return d.argmin(2) + 1


def pillars_of_stone(p, lo, hi):
    """Upright stones, long and narrow, as basalt stands."""
    ids, n, x = np.zeros((H, W), int), 1, -3
    while x < W:
        w, y = int(p.r.randint(lo, hi + 1)), GROUND + int(p.r.randint(0, 14))
        while y > 0:
            h = int(p.r.randint(16, 34))
            ids[max(y - h, 0):y, max(x, 0):x + w] = n
            n, y = n + 1, y - h
        x += w
    return ids


def wall(p, ids, rp, mortar=None, spread=0.16, hot=(), hot_share=0.0):
    """Stones with a light upper edge and a dark joint. Some are of the hot colours."""
    n = ids.max() + 1
    tone = np.array([p.r.randint(3) - 1 for _ in range(n)]) * spread
    is_hot = p.r.rand(n) < hot_share
    down = np.vstack([ids[1:], ids[-1:]]) != ids
    right = np.hstack([ids[:, 1:], ids[:, -1:]]) != ids
    joint = down | right
    up = np.vstack([ids[:1], ids[:-1]]) != ids
    v = 0.6 + tone[ids] + 0.15 * up
    v = v - 0.22 * (YY < 72) - 0.16 * (YY < 58)
    m = YY < GROUND
    p.tones(m, np.clip(v, 0.12, 0.999), rp)
    if len(hot):
        p.tones(m & is_hot[ids], np.clip(v, 0.1, 0.999), np.asarray(hot))
    p.mask(m & joint, rp[0] if mortar is None else mortar)
    if mortar is not None:
        p.mask(m & joint & (YY < 72), rp[0])


def light(p, m, x, y, rx, ry, steps=((0.95, (1, 0, 0)), (0.62, (1, 1, 0)), (0.32, (1, 1, 0)))):
    """The light of a fire on the pixels of m, in rings."""
    g = np.hypot((XX - x) / rx, (YY - y) / ry)
    for r, add in steps:
        q = m & (g < r)
        p.p[q] = np.minimum(p.p[q] + np.array(add), 7)


def torch(p, x, y, kind=0):
    """A fire on the wall: 0 a torch, 1 a bowl on a bracket, 2 two small ones on one arm."""
    if kind == 2:
        p.rect(x - 5, y + 3, 12, 1, IRON[3]); p.rect(x - 5, y + 4, 12, 1, IRON[1]); p.rect(x, y + 4, 2, 5, IRON[2])
        for q in (x - 5, x + 5):
            p.rect(q, y - 1, 2, 4, (6, 5, 3))
            p.rect(q, y - 3, 2, 2, (7, 5, 0)); p.rect(q, y - 5, 1, 2, (7, 7, 3))
        return
    if kind == 1:
        p.rect(x - 4, y, 10, 1, IRON[4]); p.rect(x - 3, y + 1, 8, 1, IRON[2]); p.rect(x - 2, y + 2, 6, 1, IRON[1])
        p.rect(x, y + 3, 2, 5, IRON[2])
        for k, (a, w, c) in enumerate(((-4, 9, (7, 2, 0)), (-3, 8, (7, 4, 0)), (-2, 6, (7, 5, 0)), (-2, 4, (7, 6, 1)), (-1, 3, (7, 7, 3)), (0, 2, (7, 6, 1)), (1, 1, (7, 4, 0)), (1, 1, (7, 4, 0)))):
            p.rect(x + a, y - 1 - k, w, 1, c)
        return
    p.rect(x, y, 2, 8, (3, 1, 0)); p.rect(x - 1, y - 1, 4, 2, IRON[3])
    for k, (a, w, c) in enumerate(((-1, 4, (7, 3, 0)), (-1, 4, (7, 4, 0)), (-1, 3, (7, 6, 1)), (0, 2, (7, 7, 4)), (0, 2, (7, 6, 1)), (1, 1, (7, 4, 0)), (1, 1, (7, 4, 0)))):
        p.rect(x + a, y - 2 - k, w, 1, c)


# ---------------------------------------------------------------- windows and doors
GLOW = ((6, 2, 0), (7, 4, 0), (7, 6, 2))


def lancet(p, col, frame, glow=GLOW):
    """A window with a pointed head, 8 by 15, with glass in lead."""
    x, y = X0 + col * 8, 73
    half = (1, 2, 3, 3) + (4,) * 11
    for j, a in enumerate(half):
        p.rect(x + 4 - a, y + j, 2 * a, 1, frame[-1])
        p.rect(x + 4, y + j, a, 1, frame[-3])
        if j > 0 and j < 14:
            for i in range(5 - a, 3 + a):
                c = glow[2] if i in (3, 4) and j > 5 else glow[1] if 2 <= i <= 5 and j > 2 else glow[0]
                if i == 4 or j in (5, 10):
                    c = (1, 0, 0)
                p.put(x + i, y + j, c)
    p.rect(x - 1, y + 14, 10, 1, frame[-1]); p.rect(x - 1, y + 15, 10, 1, frame[0])


def lights3(p, col, frame, glow=GLOW):
    """A narrow window of three square lights, one over the other."""
    x, y = X0 + col * 8 + 2, 74
    p.rect(x - 1, y - 1, 7, 14, frame[0])
    p.rect(x, y, 5, 12, frame[-2]); p.rect(x, y, 5, 1, frame[-1]); p.rect(x, y, 1, 12, frame[-1])
    for j in (1, 5, 9):
        h = 3 if j < 9 else 2
        p.rect(x + 1, y + j, 3, h, glow[1])
        p.rect(x + 1, y + j, 2, h, glow[2])
        p.rect(x + 1, y + j, 3, 1, glow[0])


def door(p, col, rp, frame, studs=False, horns=False):
    """A door of 8 by 16 under a red lintel. studs: a lattice of iron over it. horns: the ends of the lintel stand up."""
    x, y = X0 + col * 8, 112
    p.rect(x - 1, y, 10, 16, frame[0])
    if horns:
        p.rect(x, y - 2, 8, 1, frame[0]); p.rect(x, y - 2, 1, 1, frame[-1]); p.rect(x + 7, y - 2, 1, 1, frame[-2])
        p.rect(x - 1, y - 3, 2, 2, frame[-1]); p.rect(x + 7, y - 3, 2, 2, frame[-2])
        p.rect(x, y - 1, 8, 1, frame[-1])
    else:
        p.rect(x - 1, y - 2, 10, 1, frame[-1]); p.rect(x - 1, y - 1, 10, 1, frame[-3])
    if studs:
        p.rect(x, y, 8, 16, rp[-3])
        for i in (0, 3, 6):
            p.rect(x + i, y, 1, 16, rp[-1]); p.rect(x + i + 1, y, 1, 16, rp[-4])
        for j in (3, 7, 11):
            p.rect(x, y + j, 8, 1, IRON[4]); p.rect(x, y + j + 1, 8, 1, IRON[1])
        p.rect(x, y, 8, 1, rp[-1])
    else:
        for i, k in enumerate((-2, -3, -5, -2, -3, -5)):
            p.rect(x + 1 + i, y + 1, 1, 15, rp[k])
        for j in (3, 11):
            p.rect(x + 1, y + j, 4, 1, IRON[4]); p.rect(x + 1, y + j + 1, 4, 1, IRON[1])
        p.rect(x + 5, y + 7, 1, 2, (7, 6, 1))


# ---------------------------------------------------------------- the floor
def joint(p, xa, ya, xb, yb, c):
    """A joint from the back to the front, without gaps."""
    last = None
    for y in range(ya, yb):
        x = int(round(xa + (xb - xa) * (y - ya) / max(yb - ya, 1)))
        a = x if last is None else last + (x > last) - (x < last)
        p.rect(min(a, x), y, abs(x - a) + 1, 1, c)
        last = x


def spread(y):
    """How much wider the floor is at row y than at the wall."""
    return 0.62 + 0.62 * (y - GROUND) / (H - GROUND)


def floor(p, rp, kind, rows, size, tones=(3, 4, 4, 5), wear=()):
    """flags: square stones in rows. boards: planks that run away from us. across: planks from side to side.
    rows: the first row of each course. wear: (x, y, length) of worn places."""
    ys = [GROUND + r for r in rows] + [H]
    if kind == 'boards':
        n = int(160 / spread(GROUND) / size) + 2
        edge = lambda k, y: 160 + (k + 0.5) * size * spread(y)
        for k in range(-n, n):
            c = rp[tones[p.r.randint(len(tones))]]
            for y in range(GROUND, H):
                a, b = int(round(edge(k, y))), int(round(edge(k + 1, y)))
                p.rect(a, y, max(b - a, 0), 1, c)
        for k in range(-n, n + 1):
            joint(p, edge(k, GROUND), GROUND, edge(k, H), H, rp[1])
        for k in range(-n, n):                              # the ends of the boards
            y = ys[1 + (k * 2) % 5 % max(len(ys) - 2, 1)]
            a, b = int(round(edge(k, y))), int(round(edge(k + 1, y)))
            p.rect(a, y, b - a, 1, rp[1]); p.rect(a + 1, y + 1, b - a - 1, 1, rp[max(tones) + 1])
    else:
        for r, (a, b) in enumerate(zip(ys, ys[1:])):
            shift = (0.0, 0.5, 0.2, 0.7, 0.35)[r % 5]
            wide = size if kind == 'flags' else size * (1 + (r * 3 % 4) * 0.25)
            n = int(160 / spread(a) / wide) + 3
            edge = lambda k, y: 160 + (k + shift) * wide * spread(y)
            for k in range(-n, n):
                t = tones[p.r.randint(len(tones))]
                for y in range(a, b):
                    x0, x1 = int(round(edge(k, y))), int(round(edge(k + 1, y)))
                    p.rect(x0, y, max(x1 - x0, 0), 1, rp[t])
            p.rect(0, a, W, 1, rp[max(tones) + 1] if r else rp[1])
            for k in range(-n, n + 1):
                joint(p, edge(k, a), a, edge(k, b), b, rp[1])
            p.rect(0, b - 1, W, 1, rp[1])
    for x, y, n in wear:
        p.rect(x, y, n, 1, rp[0]); p.rect(x + 1, y + 1, n, 1, rp[min(max(tones) + 1, len(rp) - 1)])
    p.rect(0, GROUND, W, 3, rp[1]); p.rect(0, GROUND, W, 1, rp[0])


# ---------------------------------------------------------------- the pillars at the sides
def pillar(p, x, y0, w, rp, kind=0):
    """0 round with drums, 1 square with a sunk panel, 2 a bundle of three shafts, 3 round with a carved band."""
    n = len(rp)
    for y in range(y0, GROUND):
        for t in range(w):
            f = t / (w - 1)
            v = 0.9 - 0.75 * f
            if kind == 1:
                v = 0.8 if t < 2 else 0.2 if t >= w - 2 else 0.35 if t == 2 else 0.55
            if kind == 2:
                g = (t * 3 / w) % 1
                v = 0.92 - 0.6 * g - 0.12 * int(t * 3 / w)
            if kind != 2 and (y - y0) % 16 == 15:
                v -= 0.2
            if kind == 3 and 18 <= y - y0 < 28:
                v = v * 0.5 + 0.4 * ((t + (y - y0)) // 3 % 2)
            p.put(x + t, y, rp[int(np.clip(v, 0, 0.99) * n)])
    p.rect(x + w, y0 + 5, 2, GROUND - y0 - 5, rp[0])
    for a, y, h in ((3, y0, 3), (2, y0 + 3, 2), (2, GROUND - 7, 3), (4, GROUND - 4, 4)):
        p.rect(x - a, y, w + 2 * a, h, rp[-3]); p.rect(x - a, y, w + 2 * a, 1, rp[-1]); p.rect(x - a, y + h - 1, w + 2 * a, 1, rp[1])


# ---------------------------------------------------------------- the roof of trusses
MAIN = ([(160, 74), (128, 64), (26, 32), (0, 24)], [(160, 92), (128, 80), (66, 57), (29, 46), (0, 34)])
SECOND = ([(160, 60), (128, 48), (89, 32), (9, 0)], [(160, 71), (128, 57), (73, 33), (0, 1)])
THIRD = ([(160, 45), (128, 31), (59, 0)], [(160, 55), (128, 40), (113, 32), (45, 0)])
FOURTH = ([(160, 29), (95, 0)], [(160, 37), (80, 0)])
PURLINS = (((160, 23), (128, 40), (113, 48), (100, 54)), ((124, 0), (107, 17), (97, 32), (87, 40), (80, 48)), ((54, 0), (45, 18), (36, 38)))
TIE = (47, 57)                  # the rows of the tie beam


def timber(p, m, d, t, rp, grain, dim=0):
    """A beam with its grain along it: d is the depth in it, t how deep it is."""
    n = len(rp)
    i = 2 + (grain > 0.4).astype(int) + (grain > 0.62)
    i = np.where(d < 1, n - 1, np.where(d < 2, n - 2, np.where(d >= t - 1.01, 0, np.where(d >= t - 2.5, 1, i))))
    i = np.clip(i - dim, 0, n - 1)
    p.p[m] = np.asarray(rp)[i][m]


def trusses(p, rp, boards=((0, 0, 0), (1, 0, 0)), fan=9, carve='', straps=(), far=0):
    """Rafters that come down from the ridge to both sides, with a tie beam across the first pair."""
    bottom = line(MAIN[1])
    under = YY < np.where(UU < 66, TIE[0], bottom)
    a = np.arctan2(YY - 80.0, UU - 53.0)                    # the boards of the roof run to one point
    k = np.floor(a * fan).astype(int)
    p.mask(under, boards[0])
    p.mask(under & (k % 3 == 0), boards[1])
    n = p.noise(44, 2.2, 1)
    for pts in PURLINS:
        for (u0, y0), (u1, y1) in zip(pts, pts[1:]):
            c = max(abs(u1 - u0), abs(y1 - y0))
            for q in range(c + 1):
                u, y = int(round(u0 + (u1 - u0) * q / c)), int(round(y0 + (y1 - y0) * q / c))
                for x in (159 - u, 160 + u):
                    p.rect(x, y, 2, 1, rp[4 - far]); p.rect(x, y + 1, 2, 1, rp[2 - far]); p.rect(x, y + 2, 2, 1, rp[0])
    for q, (top, low) in enumerate((FOURTH, THIRD, SECOND, MAIN)):
        t, b = np.floor(line(top)), np.floor(line(low))
        d = YY - t
        r = (d + 9 * q).astype(int) % H
        g = n[r, (UU + 40 * RIGHT + 60 * q) % W]
        timber(p, (d >= 0) & (YY < b), d, b - t, rp, g, (1 if q < 3 else 0) * far + RIGHT * (d > 1))
        if q == 3:
            if carve == 'studs':
                for u in range(8, 158, 12):
                    y = int(np.interp(u, *zip(*sorted(top))) + np.interp(u, *zip(*sorted(low)))) // 2 - 1
                    for x in (158 - u, 160 + u):
                        p.rect(x, y, 3, 3, rp[0]); p.rect(x, y, 2, 2, IRON[4])
            if carve == 'groove':
                z = (UU > 4)
                p.mask(z & (d == 5), rp[0]); p.mask(z & (d == 6), rp[-2])
                p.mask(z & (UU > 34) & (d == 10), rp[0]); p.mask(z & (UU > 34) & (d == 11), rp[-2])
            if carve == 'notch':
                z = (UU > 30) & (UU % 10 < 4) & (d >= 5) & (d < 9)
                p.mask(z, rp[1]); p.mask(z & (d == 8), rp[-2])
            for s in straps:
                z = (d >= 0) & (YY < b) & (UU >= s) & (UU < s + 5)
                p.mask(z, IRON[2]); p.mask(z & (UU == s + 4), IRON[1])
                p.mask(z & (d < 1), IRON[5])
                p.mask(z & ((d == 4) | (d == 5)) & (UU > s) & (UU < s + 3), IRON[5])
    d = YY - TIE[0]                                         # the tie beam, let into the rafters
    m = (d >= 0) & (YY < TIE[1]) & (YY >= np.floor(bottom))
    timber(p, m, d, TIE[1] - TIE[0], rp, n[(YY + 50) % H, XX])
    if carve == 'studs':
        for u in range(5, 34, 12):
            for x in (158 - u, 160 + u):
                p.rect(x, 51, 3, 3, rp[0]); p.rect(x, 51, 2, 2, IRON[4])
    if carve == 'groove':
        p.mask(m & (d == 4), rp[0]); p.mask(m & (d == 5), rp[-2])
    if carve == 'notch':
        p.mask(m & (UU % 10 < 4) & (d >= 3) & (d < 7), rp[1]); p.mask(m & (UU % 10 < 4) & (d == 6), rp[-2])
    p.mask((UU == 0) & ~RIGHT & (YY >= 24) & (YY < 34), rp[0])                  # the two rafters meet
    for x in (95 + X0, 159 + X0):                           # the pegs
        p.rect(x, 48, 2, 1, rp[0])
    return bottom


# ---------------------------------------------------------------- the vault
RIM = [(160, 124), (136, 98), (128, 88), (120, 79), (112, 71), (96, 61), (90, 57), (71, 49), (52, 41), (49, 40), (26, 39), (25, 38), (9, 38), (8, 37), (0, 37)]
STEP = [(160, 72), (120, 71), (119, 64), (118, 62), (115, 58), (106, 49), (95, 44), (86, 40), (65, 32), (40, 25), (21, 22), (20, 21), (0, 21)]
FACE = [(160, 96), (128, 64), (96, 32), (80, 18), (62, 7), (48, 0), (0, -9)]


def vault(p, rp, stone, rim, ribs=9, groove=(1, 0, 0), soffit=(0, 0, 0)):
    """An arch in front of the wall: its face, a stepped moulding, the dark underside with its ribs, and the rim."""
    r, s, f = line(RIM), line(STEP), line(FACE)
    out = YY < r
    x = (UU + 0.5) / 142
    a = np.arctan2(x, (128.0 - YY) / 92)                    # the joints of the arch run out from one point
    k = np.floor(a * ribs * 2 / np.pi * 2).astype(int)
    p.mask(out, soffit)
    p.mask(out & (k % 2 == 0), groove)
    near = out & (YY >= r - 5)                              # the edge stones of the arch
    p.mask(near, rp[2])
    p.mask(near & (k % 2 == 0), rp[1])
    p.mask(near & (YY < r - 4), rp[0])
    m = (YY < s) & (UU <= 128) | (YY < f)                   # the moulding in three steps
    w = np.clip((s - YY) / np.maximum(s - f, 1), 0, 0.999)
    i = np.where(w < 0.34, 1, np.where(w < 0.6, 2, 3))
    p.p[m] = np.asarray(rp)[np.clip(i, 0, len(rp) - 1)][m]
    c = np.floor(a * ribs * 2.5 / np.pi * 2).astype(int)      # the joints of its stones
    p.mask(m & (np.roll(c, 1, 1) != c) & (w >= 0.34), rp[1])
    p.mask(m & (YY >= s - 1), rp[4])
    ids = stone
    face = YY < f
    feet = out & (UU > 112) & (YY >= np.where(UU <= 120, 72, np.where(UU < 128, 80, 60)))
    j = (np.vstack([ids[1:], ids[-1:]]) != ids) | (np.hstack([ids[:, 1:], ids[:, -1:]]) != ids)
    top = np.vstack([ids[:1], ids[:-1]]) != ids
    b = face | feet
    tone = np.array([p.r.randint(2) for _ in range(ids.max() + 1)])
    c = np.clip(len(rp) - 4 + tone[ids] + top, 0, len(rp) - 1)
    p.p[b] = np.asarray(rp)[c][b]
    p.mask(b & j, rp[1])
    p.mask(face & (YY >= f - 1) & (UU <= 128), rp[-1])
    p.mask(out & (YY >= np.floor(r) - 1) & (UU < 132), rim[1])
    p.mask((YY >= np.floor(r)) & (YY < np.floor(r) + 1) & (UU < 132), rim[0])
    return r


def start(seed):
    return Pic(seed)


def end(p):
    """Gives each pixel that stands alone the colour that most of its neighbours have."""
    p.p = np.clip(p.p, 0, 7)
    for _ in range(4):
        c = np.pad(p.p @ (64, 8, 1), 1, constant_values=-1)
        near = np.stack([np.roll(c, (dy, dx), (0, 1))[1:-1, 1:-1]
                         for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))])
        for y, x in np.argwhere((near != c[1:-1, 1:-1]).all(0)):
            n = near[:, y, x].tolist()
            k = max(n, key=lambda q: (q >= 0) * n.count(q))
            p.p[y, x] = k >> 6, k >> 3 & 7, k & 7
    return p
