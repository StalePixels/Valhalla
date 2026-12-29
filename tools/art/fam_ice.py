"""The icy wastes of Hell: skies, ranges, ice, burnt castles and huts. A line of the land is a list of points (x, y) of the picture."""
import numpy as np
from pix import Pic, W, H, YY, XX, ramp, LEAF, WATER
import build as b

GROUND = 128
XS = np.arange(W)

SKY = {
    'ember': ramp((0, 0, 0), (2, 0, 1), (4, 1, 1), (6, 2, 0), n=11),
    'blood': ramp((0, 0, 0), (1, 0, 1), (3, 0, 1), (5, 0, 0), (6, 3, 1), n=11),
    'dusk': ramp((0, 0, 1), (1, 0, 2), (3, 1, 3), (5, 2, 2), (7, 4, 1), n=12),
    'smoke': ramp((0, 0, 0), (1, 1, 1), (3, 1, 1), (5, 2, 1), (6, 3, 0), n=10),
    'cold': ramp((0, 0, 0), (0, 1, 2), (0, 2, 3), (1, 4, 4), (3, 5, 5), n=10),
    'frost': ramp((0, 0, 1), (0, 1, 3), (1, 2, 4), (2, 4, 5), (4, 5, 5), n=10),
    'sour': ramp((0, 0, 0), (1, 1, 0), (3, 1, 0), (5, 3, 0), (7, 5, 1), n=11),
}
FAR = {
    'plum': ramp((1, 0, 1), (2, 0, 1), (3, 1, 1), n=5),
    'violet': ramp((1, 0, 2), (2, 1, 2), (3, 1, 3), (4, 2, 3), n=5),
    'rust': ramp((2, 0, 0), (3, 1, 1), (4, 1, 1), n=5),
}
NEAR = {
    'brown': ramp((0, 0, 0), (1, 0, 0), (3, 1, 0), n=6),
    'coal': ramp((0, 0, 0), (1, 0, 1), (2, 1, 1), n=5),
    'slate': ramp((0, 0, 0), (0, 0, 1), (1, 1, 2), (2, 2, 3), n=6),
}
ICE = {
    'lilac': ramp((1, 1, 3), (3, 3, 4), (5, 4, 5), (7, 6, 6), n=8),
    'rose': ramp((2, 1, 3), (4, 3, 5), (6, 5, 6), (7, 6, 6), n=8),
    'ash': ramp((1, 1, 2), (3, 2, 3), (5, 4, 4), (7, 6, 5), n=8),
    'blue': ramp((0, 1, 3), (2, 3, 5), (4, 5, 6), (7, 7, 7), n=8),
    'teal': ramp((0, 1, 2), (2, 4, 4), (4, 6, 6), (7, 7, 7), n=8),
    'steel': ramp((1, 1, 2), (3, 3, 4), (4, 4, 5), (6, 6, 6), n=8),
    'bone': ramp((1, 2, 2), (3, 3, 4), (5, 5, 5), (7, 7, 6), n=8),
}


def line(pts):
    return np.rint(np.interp(XS, *zip(*pts))).astype(int)


# ---------------------------------------------------------------- the sky
def sky(p, name, horizon, embers=14):
    v = YY / horizon + (p.noise(110, 6, 2) - 0.5) * 0.1
    p.tones(YY < horizon + 30, np.clip(v, 0, 0.999), SKY[name])
    p.keep = np.zeros((H, W), bool)
    for _ in range(embers):
        x, y = p.r.randint(4, W - 4), p.r.randint(3, horizon // 2 + 4)
        p.put(x, y, (5, 3, 1))
        p.keep[y, x] = True


def puff(p, y, lumps, c=((2, 0, 0), (3, 1, 1), (4, 1, 0))):
    """A heap of smoke with a flat foot at y. A lump is (x, radius)."""
    top = np.full(W, 999.0)
    for cx, r in lumps:
        e = 1 - ((XS - cx) / (r * 1.7)) ** 2
        top = np.where(e > 0, np.minimum(top, y - r * np.sqrt(np.clip(e, 0, None))), top)
    d = YY - np.rint(top)[None, :]
    m = (d >= 0) & (YY <= y + (XS // 7 + y) % 2)
    p.mask(m, c[0])
    p.mask(m & (d < 5), c[1])
    p.mask(m & (d < 2), c[2])


def streak(p, x, y, w, t, c=((2, 0, 0), (3, 1, 1), (4, 1, 0))):
    """A long thin bank of smoke, t rows thick."""
    u = np.clip(1 - np.abs((XS - x - w / 2) / (w / 2)), 0, 1)
    up = np.rint(t * np.sqrt(u) * (0.75 + 0.25 * np.sin(XS / 9 + x)))
    m = (u > 0) & (YY <= y + (u > 0.3)) & (YY > y - up)
    d = YY - (y - up)
    p.mask(m, c[0])
    p.mask(m & (d < 4), c[1])
    p.mask(m & (d < 2), c[2])


# ---------------------------------------------------------------- what is far away
def rock(p, y, rp, cell=(16, 22), foot=84, rim=None):
    """Rock below the line y, in facets, with the light from the left. rim: the colour of an edge that faces the light."""
    n = p.noise(*cell, 3)
    relief = np.roll(n, -2, 1) - np.roll(n, 2, 1)
    soft = np.convolve(np.pad(y.astype(float), 4, 'edge'), np.ones(5) / 5, 'same')[4:-4]
    slope = np.gradient(soft)
    v = 0.48 - relief * 2.6 + np.clip(-slope, -0.7, 0.7) * np.clip(1.2 - (YY - y) / 26, 0, 1) * 0.5
    m = (YY >= y) & (YY < foot)
    p.tones(m, np.clip(v, 0, 0.999), rp)
    if rim is not None:
        p.mask(m & (YY - y < 1 + (slope < -0.45)) & (slope < -0.12), rim)


def shelf(p, y, rp, foot):
    """The front of a distant sheet of ice: a bright lip, cliffs and clefts."""
    n = p.noise(9, 26, 2)
    relief = np.roll(n, -2, 1) - np.roll(n, 2, 1)
    d = YY - y
    v = 0.62 - relief * 1.3 - 0.022 * d
    m = (d >= 0) & (YY < foot)
    p.tones(m, np.clip(v, 0.12, 0.85), rp)
    p.mask(m & (d < 2), rp[-2])
    p.mask(m & (d < 1), rp[-1])


def treeline(p, y, foot):
    """A low wood at the horizon."""
    rp = LEAF['hell']
    d = YY - y
    m = (d >= 0) & (YY < foot)
    p.mask(m, rp[2])
    p.mask(m & (d < 2) & ((XS // 3) % 4 != 1), rp[4])
    p.mask(m & (d < 1) & ((XS // 4) % 3 != 0), rp[6])
    p.mask(m & (YY >= foot - 1), rp[0])


def sea(p, y0, y1):
    """Dark water that carries the glow of the sky."""
    rp = ramp((0, 0, 1), (0, 0, 3), (1, 1, 4), (2, 2, 5), (4, 3, 5), n=7)
    m = (YY >= y0) & (YY < y1)
    v = 0.5 - 0.25 * (YY - y0) / (y1 - y0) + (p.noise(30, 3, 2) - 0.5) * 0.7
    p.tones(m, np.clip(v, 0, 0.84), rp)
    for y in range(y0 + 1, y1 - 1, 2):
        for _ in range(9):
            x, n = p.r.randint(-6, W), p.r.randint(4, 9 + (y - y0) // 2)
            p.rect(x, y, max(n + min(x, 0), 0), 1, (6, 3, 1) if p.r.rand() < 0.45 else (5, 5, 6))
    p.rect(0, y0, W, 1, (6, 3, 1))


# ---------------------------------------------------------------- the ice
def ice(p, rp, y0, far, near, grain=(80, 6), light=0.0):
    """Ice from y0 to the front. far and near are the crests of two swells."""
    n = p.noise(*grain, 3) - 0.5
    v = np.where(YY < far, 0.46 + 0.34 * n, np.where(YY < near, 0.56 + 0.42 * n, 0.66 + 0.36 * n)) + light
    for crest, h, k in ((far, 4, 0.14), (near, 8, 0.17)):
        s = np.gradient(np.convolve(np.pad(crest.astype(float), 6, 'edge'), np.ones(9) / 9, 'same')[6:-6])
        up, down = crest - YY, YY - crest
        v = v - np.where((up > 0) & (up <= h), k * (1 - up / (h + 1)), 0)
        v = v - np.where((down >= 0) & (down < h), np.clip(s * 1.5, -0.12, 0.22) * (1 - down / h), 0)
    m = YY >= y0
    p.tones(m, np.clip(v, 0.2, 0.93), rp)
    for crest in (far, near):
        p.mask(m & (YY == crest), rp[-1])
        p.mask(m & (YY == crest - 1), rp[3])


def drift(p, rp, x, y, n, a=None):
    """Blown snow: a light edge over a blue shadow, n long, with its foot at y."""
    a = min(1 + n // 9, 4) if a is None else a
    for k in range(n):
        t = int(round(a * np.sin(np.pi * (k / n) ** 0.8)))
        for q in range(t):
            p.put(x + k, y - q, rp[2 + (q > 0) + (k < n // 3)])
        p.put(x + k, y - t, rp[-1])


def crack(p, rp, x, y, n):
    """A crack in the ice with a light lip."""
    for k in range(n):
        if k % 6 == 5 and k < n - 3:
            y += (1, 0, -1, 0)[(k // 6 + x) % 4]
        p.put(x + k, y, rp[0])
        p.put(x + k, y + 1, rp[-1])


def shard(p, rp, x, y, s):
    """A block of ice that stands up."""
    for j in range(s):
        for i in range(-(j + 1) // 2, j // 2 + 2):
            p.put(x + i, y - s + j, rp[-1] if i < 0 else rp[3] if i < 1 + j // 4 else rp[1])
    p.rect(x + s // 2 + 1, y - 1, s // 2 + 1, 1, rp[2])


def marks(p, rp, drifts=(), cracks=(), shards=()):
    for t in drifts:
        drift(p, rp, *t)
    for t in cracks:
        crack(p, rp, *t)
    for t in shards:
        shard(p, rp, *t)


# ---------------------------------------------------------------- what is built
RED = ramp((2, 0, 0), (3, 0, 0), (4, 1, 0), (5, 2, 1), n=6)


def stones(p, x, y, w, h, rp, scorch, bh=5):
    """Cut stone, lit from the left. scorch(i, j) is the chance that a stone is burnt red."""
    for row in range((h + bh - 1) // bh):
        at = -int(p.r.randint(3, 9))
        while at < w:
            bw = int(p.r.randint(6, 12))
            t = p.r.uniform(-0.12, 0.12)
            mid = min(max(at + bw // 2, 0), w - 1)
            r = RED if p.r.rand() < scorch(mid, row * bh) else rp
            for j in range(min(bh, h - row * bh)):
                for i in range(max(at, 0), min(at + bw, w)):
                    f = i / max(w - 1, 1)
                    v = 0.62 + t - 0.4 * max(f - 0.45, 0) / 0.55 + (0.1 if j == 0 else 0)
                    if j == bh - 1 or i == at + bw - 1:
                        v -= 0.26
                    p.put(x + i, y + row * bh + j, r[int(np.clip(v, 0, 0.99) * len(r))])
            at += bw


def edge(x, y, w, h, p, rp):
    """The red light on the left and the upper edge of a wall, the dark on its right."""
    p.rect(x, y, w, 1, RED[4])
    p.rect(x, y, 1, h, RED[3])
    p.rect(x + w - 1, y + 1, 1, h - 1, rp[0])


def tower(p, t, rp, scorch):
    row, col, h, w = t[:4]
    x, y = 32 + col * 8, 32 + row * 8
    stones(p, x, y, w * 8, h * 8, rp, scorch)
    edge(x, y, w * 8, h * 8, p, rp)


def battle(p, t, rp, scorch):
    row, col, n, out = t
    x, y, w = 32 + col * 8, 32 + row * 8, (2 * n + 1) * 8
    stones(p, x, y + 8, w, 8, rp, scorch, 4)
    edge(x, y + 8, w, 8, p, rp)
    for k in range(n + 1):
        stones(p, x + 16 * k, y, 8, 9, rp, scorch, 4)
        edge(x + 16 * k, y, 8, 9, p, rp)
    if out:                                                 # corbels and the shadow of the crown
        p.rect(x + 8, y + 16, w - 16, 3, rp[0])
        for k in range(9, w - 10, 6):
            p.rect(x + k, y + 16, 3, 2, rp[4])


GOTHIC = ('...#...', '..###..', '.#####.', '.#####.', '#######')
SHAPES = {
    'gothic': (1, 1, GOTHIC + ('#######',) * 9),
    'bars': (2, 2, ('######',) * 12),
    'low gothic': (1, 0, ('...#..', '..###.', '.#####') + ('.#####',) * 5),
    'low bars': (2, 0, ('#####',) * 8),
    'slit': (2, 0, ('.###.',) * 7 + ('#####',)),
}


def window(p, col, row, shape, rp):
    """A lit window with its frame. The names in SHAPES are those of the shapes."""
    dx, dy, m = SHAPES[shape]
    x, y, h, w = 32 + col * 8 + dx, 32 + row * 8 + dy, len(m), len(m[0])
    on = lambda i, j: 0 <= i < w and 0 <= j < h and m[j][i] == '#'
    for j in range(-1, h + 1):
        for i in range(-1, w + 1):
            if on(i, j):
                c = (7, 5, 1) if j > h // 3 else (6, 3, 0)
                if shape == 'gothic' and (i == 3 or j == 6) or shape == 'bars' and j in (3, 7) or shape == 'low bars' and j == 3:
                    c = (2, 0, 0)
                p.put(x + i, y + j, c)
            elif on(i + 1, j) or on(i, j + 1):
                p.put(x + i, y + j, RED[5])
            elif on(i - 1, j):
                p.put(x + i, y + j, rp[0])
            elif on(i, j - 1):
                p.put(x + i, y + j, rp[-1])


def gate(p, col, kind, rp):
    """kind 1: a door of pale old planks. kind 3: a portcullis below a red arch."""
    x, y = 32 + col * 8, 112
    if kind == 3:
        for i in range(-2, 18):                             # the arch
            t = int(round(4 * np.sqrt(max(1 - ((i - 7.5) / 10.5) ** 2, 0))))
            for j in range(t + 1):
                p.put(x + i, y - 1 - j, rp[0] if j < t - 2 and 0 <= i < 16 else RED[5 if j == t else 3 + ((i + 2) // 4) % 2])
        p.rect(x - 2, y, 2, 16, RED[4])
        p.rect(x + 16, y, 2, 16, RED[1])
        p.rect(x, y, 16, 16, (0, 0, 0))
        p.rect(x, y + 12, 16, 4, (1, 0, 0))
        for j in (1, 6, 11):
            p.rect(x, y + j, 16, 1, (4, 4, 5))
        for i in (1, 5, 9, 13):
            p.rect(x + i, y, 1, 16, (5, 5, 6))
            p.rect(x + i + 1, y, 1, 15, (2, 2, 3))
    else:
        p.rect(x - 2, y - 2, 19, 18, RED[1])
        p.rect(x - 2, y - 2, 19, 1, RED[5])
        p.rect(x - 2, y - 2, 1, 18, RED[4])
        for i in range(15):
            p.rect(x + i, y, 1, 16, ((6, 6, 5), (5, 5, 4), (5, 5, 4), (2, 2, 2))[i % 4])
        for j in (3, 12):
            p.rect(x, y + j, 15, 1, (1, 1, 2))
            p.rect(x, y + j + 1, 15, 1, (3, 3, 4))
        p.rect(x + 11, y + 8, 2, 2, (1, 1, 1))


def pole(p, col, row):
    """The pole of the flag, which is a sprite."""
    x, y = 32 + col * 8, 32 + row * 8 - 8
    p.rect(x, y, 1, 17, b.IRON[1])
    p.rect(x, y - 2, 1, 2, (6, 4, 1))


def torch(p, x, y):
    p.rect(x, y + 3, 2, 3, (1, 0, 0))
    p.rect(x - 1, y, 3, 3, (6, 2, 0))
    p.rect(x, y - 2, 2, 4, (7, 5, 1))


ROOF = {
    'blue': ramp((0, 0, 1), (0, 0, 3), (1, 1, 4), (2, 3, 5), n=6),
    'char': ramp((0, 0, 0), (1, 0, 0), (2, 1, 1), (3, 2, 2), n=6),
    'pitch': ramp((0, 0, 0), (0, 0, 1), (1, 1, 2), (2, 2, 3), n=6),
}
WALL = ramp((0, 0, 0), (1, 0, 0), (2, 1, 1), (3, 2, 1), n=6)


def hut(p, row, col, h, w, roof, rh, rp, made='planks', trim=None, chimney=None, snow=()):
    """A burnt hut. rh: the height of its roof in cells, 0 is a flat roof of beams. made: planks, logs or stone.
    trim: the colour of the edge of the roof. snow: (from, to) along the ridge where snow lies on it."""
    x, y, pw, ph, up = 32 + col * 8, 32 + row * 8, w * 8, h * 8, rh * 8
    if made == 'stone':
        stones(p, x, y + up, pw, ph - up, WALL, lambda i, j: 0.12)
    for j in range(up, ph):
        for i in range(pw if made != 'stone' else 0):
            q, g = (j - up, 5) if made == 'logs' else (i, 6)
            v = 0.66 + (0.1 if q // g % 3 == 1 else 0) - 0.3 * (q % g == g - 1) + 0.16 * (q % g == 0) - 0.28 * max(i / pw - 0.6, 0) / 0.4
            p.put(x + i, y + j, WALL[int(np.clip(v, 0, 0.99) * 6)])
    for i, c in ((0, RED[4]), (1, RED[1]), (pw - 2, WALL[0]), (pw - 1, RED[2])):
        p.rect(x + i, y + up, 1, ph - up, c)                # the posts at the corners
    p.rect(x, y + ph - 2, pw, 2, WALL[0])
    r = ROOF[roof]
    if rh:
        for j in range(-2, up + 1):
            inset = max(up // 2 - 2 - (j + 2), 0)
            for i in range(-2 + inset, pw + 2 - inset):
                q = (j + 2) % 4
                v = 0.74 - 0.34 * i / pw - 0.26 * (q == 3) - 0.18 * (q < 3 and (i + (j + 2) // 4 * 4) % 9 == 0)
                c = r[int(np.clip(v, 0, 0.99) * 6)]
                if j == -2:
                    c = r[-1]
                if j >= up - 1:
                    c = r[0]
                if trim is not None and (j == -2 or i < inset or j == up - 2):
                    c = trim
                p.put(x + i, y + j, c)
        lip = up // 2 - 2
    else:                                                   # beams across the top, with their ends
        p.rect(x - 1, y - 1, pw + 2, 4, WALL[2])
        p.rect(x - 1, y - 1, pw + 2, 1, RED[5])
        p.rect(x - 1, y + 3, pw + 2, 1, WALL[0])
        for i in range(3, pw - 2, 7):
            p.rect(x + i, y + 4, 3, 2, WALL[4])
            p.rect(x + i, y + 6, 3, 1, WALL[0])
        lip = 0
    top = y - (2 if rh else 1)
    for i0, i1 in snow:
        for i in range(max(i0, lip), min(i1, pw - lip)):
            e = min(i - i0, i1 - 1 - i)
            p.rect(x + i, top - (e > 2), 1, 1 + (e > 2) + (e > 1) + (i // 4 % 3 == 1 and e > 3), rp[-2])
            p.put(x + i, top - (e > 2), rp[-1])
    if chimney is not None:
        cx = x + chimney
        stones(p, cx, top - 6, 6, 7, ROOF['char'], lambda i, j: 0.3, 3)
        p.rect(cx - 1, top - 7, 8, 1, WALL[4])
        return cx + 2, top - 8


def smoke(p, at, n, lean, c=(2, 1, 1)):
    """Smoke that rises n rows and leans."""
    x, y = at
    for k in range(n):
        w = 2 + k // 6 if k < n - 6 else 2 + (n - 1 - k) // 3
        if k in (n - 4, n - 9):
            continue
        q = x + int(round(lean * k / 10 + 1.6 * np.sin(k / 3.2)))
        p.rect(q, y - k, w, 1, c)


def shade(p, rp, x0, x1, reach):
    """The shadow of a building on the ice, to its right."""
    for y in range(GROUND - 7, GROUND + 3):
        k = GROUND + 3 - y
        n = reach - k if y >= GROUND - 5 else reach - 12
        if y < GROUND:
            p.rect(x1, y, max(n, 0), 1, rp[2])
        else:
            p.rect(x0 + 3, y, x1 - x0 + max(n, 0) - 3, 1, rp[2 if y == GROUND else 3])


def foot(p, rp, x0, x1, gap=()):
    """Snow against the foot of a wall. gap: (from, to) that stays clear, before a gate."""
    x = x0 - 3
    while x < x1:
        n = p.r.randint(9, 17)
        for k in range(min(n, x1 + 3 - x)):
            t = int(round(2.4 * np.sin(np.pi * k / n)))
            if t and not (gap and gap[0] <= x + k < gap[1]):
                p.rect(x + k, GROUND - t, 1, t, rp[5])
                p.put(x + k, GROUND - t, rp[-1])
        x += n + p.r.randint(3, 22)


# ---------------------------------------------------------------- the end
def done(p):
    """Takes away single pixels that are not embers or stars."""
    a = np.clip(p.p, 0, 7)
    keep = getattr(p, 'keep', np.zeros((H, W), bool))
    for _ in range(3):
        q = a[..., 0] * 64 + a[..., 1] * 8 + a[..., 2]
        e = np.pad(q, 1, constant_values=-1)
        alone = ~keep
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    alone &= e[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] != q
        side = np.roll(a, 1, 1)
        side[:, 0] = a[:, 1]
        a[alone] = side[alone]
    p.p = a
    return p
