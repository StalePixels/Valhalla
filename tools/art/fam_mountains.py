"""The mountain locations: a far range, a dark near range, a green slope, and what stands on it.
A line is a list of points (x, y) of the game; the picture has them 32 pixels further right and down."""
import numpy as np
from pix import *
import build as b

GROUND = Y0 + 96
GLASS_LIT = [(6, 2, 0), (7, 4, 0), (7, 6, 1), (7, 7, 4)]
GLASS_DARK = [(0, 0, 1), (0, 0, 2), (1, 1, 3), (2, 3, 5)]
NIGHTBLUE = ramp((0, 0, 1), (1, 1, 3), (2, 2, 4), (3, 4, 5), n=7)
SOOT = np.array([(0, 0, 0), (1, 0, 0), (1, 1, 1), (2, 1, 1), (2, 1, 1), (3, 2, 2)])
EMBER_WOOD = ramp((1, 0, 0), (3, 0, 0), (5, 1, 0), n=4)
PALE = ramp((1, 1, 2), (3, 3, 4), (5, 5, 5), (6, 6, 6), (7, 7, 7), n=8)


def line(pts):
    """y for each x of the picture."""
    q = np.array(pts, float)
    return np.interp(np.arange(W), q[:, 0] + X0, q[:, 1] + Y0)


def smooth(y, n):
    return np.convolve(np.pad(y, n, 'edge'), np.ones(2 * n + 1) / (2 * n + 1), 'same')[n:-n]


def tidy(p, rounds=2):
    """A pixel with no neighbour of its own colour takes that of the pixel at its left."""
    for _ in range(rounds):
        q = np.pad(p.p, ((1, 1), (1, 1), (0, 0)), constant_values=-1)
        alone = np.ones((H, W), bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    alone &= (q[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] != p.p).any(2)
        alone[:, 0] = False
        ys, xs = np.where(alone)
        for y, x in zip(ys, xs):
            p.p[y, x] = p.p[y, x - 1]


# ---------------------------------------------------------------- sky
def heaven(p, rp, horizon, wave=0.12):
    v = YY / horizon + (p.noise(110, 7, 2) - 0.5) * wave
    p.tones(YY < H, np.clip(v, 0, 0.999), rp)


def puff(p, y, lumps, c, flat=1):
    """A cloud with its foot at y. Lumps are (x, half width, height); c goes dark to light. Small round heads stand on each lump."""
    m = np.zeros((H, W), bool)
    heads = []
    for x, rx, ry in lumps:
        heads.append((x, y, rx, ry + 0.4))
        for q in (-0.62, -0.2, 0.3, 0.7):
            r = ry * p.r.uniform(0.3, 0.55) + 1.4
            heads.append((x + rx * (q + p.r.uniform(-0.1, 0.1)), y - ry * np.sqrt(1 - q * q) * 0.82, r * 1.5, r))
    for x, cy, rx, ry in heads:
        m |= ((XX - x) / rx) ** 2 + ((YY - cy) / ry) ** 2 < 1
    m &= YY <= y + (XX // 7 % 3 == 1) * flat
    def deep(dx, dy):
        k = np.zeros_like(m)
        k[dy:, dx:] = m[:H - dy, :W - dx]
        return m & k
    p.mask(m, c[-1])
    p.mask(deep(1, 2), c[-2])
    p.mask(deep(2, 5), c[-3])
    if len(c) > 3:
        p.mask(deep(3, 9), c[-4])


def streak(p, x, y, w, c, h=2):
    """A long thin bank of cloud."""
    for j in range(h):
        cut = abs(j - h // 2) * w // (h * 2 + 1)
        p.rect(x + cut + j * 2, y + j, max(w - cut * 2, 4), 1, c)


def embers(p, pts, c=(6, 3, 1)):
    for x, y in pts:
        p.put(x, y, c)


# ---------------------------------------------------------------- rock
def massif(p, pts, rp, cell=(15, 24), snow=0, caps=((4, 5, 7), (6, 7, 7), (7, 7, 7)), edge=None,
           light=0.5, lean=0.8, relief=2.4, fade=44, haze=0):
    """A range of rock. Spurs run down from each summit, lit on the side that looks left."""
    y = line(pts)
    d = YY - y
    n = p.noise(cell[0], cell[1], 4)
    wob = p.noise(20, 12, 3) - 0.5
    sl = np.gradient(smooth(y, 3))
    at = np.clip(XX + wob * np.clip(d, 0, 30) * lean - np.clip(d, 0, 40) * 0.15, 0, W - 1).astype(int)
    q = np.pad(n, ((0, 0), (2, 2)), 'edge')
    v = light - (q[:, 4:] - q[:, :-4]) * relief
    v -= np.clip(sl[at], -0.6, 0.6) * np.clip(1.15 - d / fade, 0.15, 1) * 0.55
    v += haze * np.clip(d / 40, 0, 1)
    m = d >= 0
    p.tones(m, np.clip(v, 0, 0.999), rp)
    if snow:
        low = snow * (0.3 + 1.5 * p.noise(9, 30, 3)) * np.clip(1.5 - (y - y.min()) / 26, 0.35, 1.5)
        s = m & (d < low)
        p.mask(s, caps[0])
        p.mask(s & (v > light - 0.08), caps[1])
        p.mask(s & (v > light + 0.1), caps[2])
    if edge is not None:
        p.mask((d >= 0) & (d < 1) & (sl < 0.12)[None, :], edge)
    return y


# ---------------------------------------------------------------- the slope
def slope(p, pts, rp, patch=(52, 6), lo=0.3, hi=0.8, fold=0.34, deep=26):
    """The green slope: folds under its brow, long flat patches lower down."""
    y = line(pts)
    d = YY - y
    sl = np.gradient(smooth(y, 3))
    wob = p.noise(22, 9, 2) - 0.5
    at = np.clip(XX + wob * np.clip(d, 0, 24) * 0.9 - np.clip(d, 0, 24) * 0.3, 0, W - 1).astype(int)
    n = p.noise(patch[0], patch[1], 3)
    k = np.clip(1.1 - d / deep, 0, 1)
    calm = 1 - 0.3 * np.clip((YY - 112) / 12, 0, 1)
    v = (lo + hi) / 2 + (n - 0.5) * (hi - lo) * 1.5 * (1 - 0.45 * k) * calm - np.clip(sl[at], -0.7, 0.7) * k * fold * 1.5
    m = d >= 0
    p.tones(m, np.clip(v, 0.02, 0.98), rp)
    p.mask((d >= 0) & (d < 1) & (sl < 0.15)[None, :], rp[-1])
    p.mask((d >= 0) & (d < 1) & (sl >= 0.15)[None, :], rp[-3])
    return y


STONES = [['.ll..', 'lmmd.', 'lmmdd'], ['..ll..', '.lmmd.', 'lmmmdd'], ['.lld', 'lmmd'],
          ['...lll..', '..lmmmd.', '.lmmmmdd', 'lmmmmddd'], ['..lll...', '.lmmmd..', 'lmmmmdld', 'lmmmddmd']]


def rock(p, x, y, kind, rp):
    """A stone with its foot at y."""
    shape = STONES[kind % len(STONES)]
    tone = {'l': rp[-1], 'm': rp[len(rp) // 2], 'd': rp[1 + len(rp) // 6]}
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            if ch != '.':
                p.put(x + i, y - len(shape) + 1 + j, tone[ch])
    p.rect(x + 1, y + 1, len(shape[0]) + 1, 1, rp[0])


def clump(p, x, y, rp, h=3):
    """A clump of grass: blades that spread from a dark foot."""
    p.rect(x - 1, y + 1, 5, 1, rp[1])
    for k in range(h):
        p.put(x + 1, y - k, rp[-1] if k == h - 1 else rp[-2])
        if k < h - 1:
            p.put(x - k // 2, y - k, rp[-2])
            p.put(x + 2 + (k + 1) // 2, y - k, rp[-3])


def strewn(p, pts, rp, stone):
    """The band of small stones and clumps across the slope, at points of the game."""
    for x, y in pts:
        k = (x * 13 + y * 7) % 11
        if k < 4:
            rock(p, x + X0, y + Y0, k, stone)
        else:
            clump(p, x + X0, y + Y0, rp, 2 + k % 3)


def meadow(p, y0, y1, count, rp, keep=()):
    """Clumps over the lower ground. keep: spans (x0, x1) of the picture that stay bare."""
    for _ in range(count):
        x, y = p.r.randint(4, W - 4), p.r.randint(y0, y1)
        if any(a <= x <= c for a, c in keep) and y < GROUND + 4:
            continue
        clump(p, x, y, rp, 2 + (y > 140) + p.r.randint(2))


def heath(p, pts, c):
    """Drifts of small flowers: (x, y, width) of the picture. c is stalk, shade, bloom."""
    for x, y, w in pts:
        for i in range(w // 4 + 2):
            u = x + int(i * 4 + p.r.randint(0, 3))
            v = y + int(p.r.randint(-4, 5))
            p.rect(u, v, 1, 2, c[0])
            p.rect(u, v - 1, 2, 1, c[2] if i % 3 else c[1])


def verge(p, rp, top=126):
    """The rough turf along the front: broken lips of ground, each lit above and dark below."""
    for y in range(top + Y0, H - 1, 3):
        x = -int(p.r.randint(0, 12))
        while x < W:
            w = int(p.r.randint(9, 27))
            u = y + int(p.r.randint(-1, 2))
            for i in range(w):
                if i % 5 == 4:
                    u += (i < w // 2) * -1 + (i >= w // 2) * 1
                if 0 <= x + i < W and top + Y0 <= u < H - 1:
                    p.put(x + i, u, rp[-3])
                    p.put(x + i, u + 1, rp[1])
            x += w + int(p.r.randint(8, 30))


def road(p, rp, brow, seed=0):
    """A road from row 13 to row 16, with the ruts of carts."""
    a = Y0 + 104 + (np.sin(np.arange(W) / 23.0 + seed) > 0.3)
    c = Y0 + 128 - (np.sin(np.arange(W) / 17.0 + seed * 2) > 0.4)
    m = (YY >= a) & (YY < c)
    p.tones(m, np.clip(0.56 + 0.44 * (p.noise(60, 4, 3) - 0.5), 0.2, 0.9), rp)
    p.mask((YY >= a) & (YY < a + 1), rp[0])
    p.mask((YY >= a + 1) & (YY < a + 2), rp[-3])
    for q, f in ((8, 31.0), (17, 41.0)):
        t = Y0 + 104 + q + np.rint(np.sin(np.arange(W) / f + seed + q))
        p.mask((YY >= t) & (YY < t + 1), rp[1])
        p.mask((YY >= t + 1) & (YY < t + 2), rp[-2])
    p.mask((YY >= c - 1) & (YY < c), rp[-1])
    p.mask((YY >= c) & (YY < c + 1), brow)
    for _ in range(26):
        x, y = p.r.randint(4, W - 8), p.r.randint(Y0 + 107, Y0 + 125)
        p.rect(x, y, 3, 1, rp[-1])
        p.rect(x + 1, y + 1, 3, 1, rp[1])


# ---------------------------------------------------------------- windows and doors
ARCH = ['..##..', '.####.', '######', '######', '######', '######', '######']
POINT = ['..#..', '.###.', '#####', '#####', '#####', '#####', '#####', '#####']
PANES = ['####', '####', '####', '----', '####', '####', '####', '####']
SLIT = ['.##.', '.##.', '.##.', '.##.', '.##.', '.##.', '.##.', '####']
LANCET = ['.##.', '####', '####', '----'] + ['####'] * 11
TWIN = ['...#...', '..###..', '..###..', '.#####.', '.##|##.'] + ['###|###'] * 9


def pane(p, x, y, shape, frame, lit):
    """A window with its corner at (x, y) of the game. # is glass, - and | are bars, frame is (light, shade)."""
    x, y = x + X0, y + Y0
    hh, w = len(shape), len(shape[0])
    solid = lambda i, j: 0 <= i < w and 0 <= j < hh and shape[j][i] != '.'
    for j in range(-1, hh + 1):
        for i in range(-1, w + 1):
            if solid(i, j):
                ch = shape[j][i]
                if ch in '-|':
                    c = (2, 0, 0) if lit else frame[1]
                elif lit:
                    k = 3 - int(2.2 * abs(i - (w - 1) / 2) / (w / 2)) - (j < 2)
                    c = GLASS_LIT[max(k, 0)]
                else:
                    c = GLASS_DARK[0 if j < 2 or i == 0 else 2 if i > w // 2 else 1]
                p.put(x + i, y + j, c)
            elif any(solid(i + s, j + t) for s, t in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                p.put(x + i, y + j, frame[0] if i < w // 2 or j >= hh else frame[1])
    p.rect(x - 1, y + hh, w + 2, 1, frame[0])


def plank_gate(p, x, y, wood, iron, st):
    """A square gate of upright planks, 16 by 16, hung at the left."""
    x, y = x + X0, y + Y0
    p.rect(x - 2, y - 3, 20, 19, st[3])                     # posts and lintel
    p.rect(x - 2, y - 3, 20, 1, st[-1])
    p.rect(x - 2, y - 3, 1, 19, st[-1])
    p.rect(x + 17, y - 2, 1, 18, st[1])
    p.rect(x - 1, y - 1, 18, 17, st[0])
    for i in range(1, 15):
        p.rect(x + i, y + 1, 1, 15, wood[(5, 4, 1)[i % 3]] if i < 11 else wood[(4, 3, 1)[i % 3]])
    for j in (4, 12):                                       # hinges
        p.rect(x + 1, y + j, 9, 1, iron[4])
        p.rect(x + 1, y + j + 1, 9, 1, iron[1])
    p.rect(x + 11, y + 8, 3, 2, iron[5])                    # the latch
    p.rect(x + 11, y + 10, 3, 1, iron[0])
    p.rect(x - 3, y + 16, 22, 1, st[4])


def pole(p, col, row):
    """The pole; its flag is a sprite."""
    x, y = X0 + col * 8, Y0 + row * 8 - 8
    p.rect(x, y, 1, 18, b.IRON[1])
    p.rect(x, y - 1, 2, 1, (7, 6, 1))


# ---------------------------------------------------------------- huts
def smoke(p, x, y, n, c, drift):
    """Smoke in one ribbon that widens and wavers as it rises."""
    for k in range(n * 5):
        cx = x + drift * k * 0.5 + 1.6 * np.sin(k / 3.4) * min(k / 8, 1)
        w = 1 + k // 5 - max(0, k - n * 5 + 4)
        p.rect(int(round(cx - w / 2)), y - k, max(w, 1), 1, c[0])
        if w > 2:
            p.rect(int(round(cx - w / 2)), y - k, w // 2, 1, c[1])


def cottage(p, t, wall, roof, post, style='plank', chimney=0.75, puffs=((3, 1, 1), (4, 1, 1)), drift=0.4, eave=None, up=None):
    """A hut on its box of cells: (row, column, rows, columns, ..., rows of roof)."""
    row, col, h, w = t[:4]
    rh = int(max(t[7], 1) * 8)
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    if chimney:
        cx = x + int(pw * chimney)
        smoke(p, cx + 2, y - 10, 5, puffs, drift)
        p.rect(cx, y - 6, 5, 8, wall[2])
        p.rect(cx, y - 6, 2, 8, wall[-2])
        p.rect(cx - 1, y - 7, 7, 2, wall[-1])
        p.rect(cx + 4, y - 5, 1, 7, wall[0])
    for j in range(rh, ph):                                 # the wall
        for i in range(pw):
            f = i / pw + (j // 4 % 2) * 0.05 * (style != 'plank')
            k = len(wall) - 2 - (f > 0.55) - (f > 0.85)
            if style == 'log' and j % 4 == 3 or style == 'plank' and i % 6 == 5:
                k -= 2
            if style == 'log' and j % 4 == 0 or style == 'plank' and i % 6 == 0:
                k += 1
            if style == 'stone' and (j % 5 == 4 or (i + (j // 5) * 5) % 11 == 10):
                k -= 1
            if j < rh + 3:
                k -= 2
            p.put(x + i, y + j, wall[int(np.clip(k, 0, len(wall) - 1))])
    for i in (0, pw - 2):                                   # corner posts
        p.rect(x + i, y + rh, 1, ph - rh, post[-1])
        p.rect(x + i + 1, y + rh, 1, ph - rh, post[1])
    p.rect(x, y + ph - 1, pw, 1, wall[0])
    for j in range(rh + 1):                                 # the roof
        inset = max(0, (rh * 5 // 8 - j) // 2) if rh > 8 else max(0, 2 - j)
        a, c = -2 + inset, pw + 2 - inset
        for i in range(a, c):
            f = (i - a) / (c - a) + (j // 4 % 3) * 0.07
            k = len(roof) - 3 - (f > 0.45) - (f > 0.8)
            if j % 4 == 3:
                k -= 1
            elif (i + (j // 4) * 4) % 9 == 0:
                k -= 1
            if j == 0:
                k = len(roof) - 1
            if j == rh:
                k = 0
            p.put(x + i, y + j, roof[int(np.clip(k, 0, len(roof) - 1))])
    if eave is not None:                                    # a coloured board along the roof
        p.rect(x + 1, y, pw - 2, 1, eave[-1])
        p.rect(x - 2, y + rh - 1, pw + 4, 1, eave[-2])
        for j in range(3, rh - 1):
            inset = max(0, (rh * 5 // 8 - j) // 2) if rh > 8 else 0
            p.put(x - 2 + inset, y + j, eave[-1])
            p.put(x + pw + 1 - inset, y + j, eave[2])


# ---------------------------------------------------------------- stone
def masonry(p, x, y, w, h, rp, bh=5, long=(6, 12), worn=None, shade=0.42):
    """Cut stone lit from the left. worn: (from, to) of the width where stones are patched and dark."""
    for row in range((h + bh - 1) // bh):
        at = -int(p.r.randint(2, 8))
        while at < w:
            bw = int(p.r.randint(*long))
            t = p.r.uniform(-0.1, 0.1)
            mid = (at + bw / 2) / w
            if worn and worn[0] <= mid <= worn[1] and p.r.rand() < 0.34:
                t -= 0.2
            for j in range(min(bh, h - row * bh)):
                for i in range(max(at, 0), min(at + bw, w)):
                    f = i / max(w - 1, 1)
                    v = 0.68 + t - shade * max(f - 0.45, 0) / 0.55 + (0.12 if f < 0.06 else 0)
                    v += 0.1 * (j == 0) - 0.24 * (j == bh - 1 or i == at + bw - 1)
                    p.put(x + i, y + row * bh + j, rp[int(np.clip(v, 0, 0.99) * len(rp))])
            at += bw


def keep(p, t, rp, foot, **kw):
    row, col, h, w = t[:4]
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    masonry(p, x, y, pw, ph, rp, **kw)
    p.rect(x + pw - 1, y, 1, ph, rp[0])
    for k in range(0, pw, 4):                               # grass against the foot of the wall
        for j in range(1 + (k * 7 + col) % 3):
            p.rect(x + k + j, y + ph - 1 - j, max(4 - j * 2, 1), 1, foot)


def crown(p, t, rp, **kw):
    """Battlements: merlons of one cell, gaps of one cell, over a wall of one row."""
    row, col, n, out = t
    x, y, w = X0 + col * 8, Y0 + row * 8, (2 * n + 1) * 8
    masonry(p, x, y + 8, w, 8, rp, bh=4, **kw)
    for k in range(n + 1):
        masonry(p, x + 16 * k, y, 8, 9, rp, bh=4, shade=0.1)
        p.rect(x + 16 * k, y, 8, 1, rp[-1])
        p.rect(x + 16 * k + 7, y + 1, 1, 8, rp[1])
        if k < n:
            p.rect(x + 16 * k + 8, y + 8, 8, 1, rp[-1])
    p.rect(x + w - 1, y + 1, 1, 15, rp[1])
    if out:                                                 # corbels, and the shadow that they throw
        p.rect(x + 1, y + 15, w - 2, 1, rp[1])
        p.rect(x + 8, y + 16, w - 16, 4, rp[1])
        for k in range(8, w - 10, 6):
            p.rect(x + k, y + 16, 3, 3, rp[4])
            p.rect(x + k + 2, y + 16, 1, 3, rp[2])


def legal(p):
    """The two colours that the machine shows as clear become their neighbour."""
    p.p = np.clip(p.p, 0, 7)
    p.p[(p.p[..., 0] == 7) & (p.p[..., 1] == 0) & (p.p[..., 2] >= 6)] = (6, 0, 7)
    return p
