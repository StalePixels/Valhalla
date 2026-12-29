"""The marshes: far wet ground, a wavy bank, pools with reeds, a road or a near bank, and what stands there.

A location gives its lines as points (x, y) of the picture. A pool is a list of (y, left, right)."""
import numpy as np
from pix import *
import build as b

HZ = Y0 + 48                    # the far edge of the marsh
GROUND = Y0 + 96                # the foot of the walls
ROAD = Y0 + 104


def line(pts):
    """y for each x, through the points."""
    return np.rint(np.interp(np.arange(W), *zip(*pts)))


def tidy(p, rounds=2):
    """Joins each pixel that stands alone to the colour most common round it."""
    for _ in range(rounds):
        a = p.p[..., 0] * 64 + p.p[..., 1] * 8 + p.p[..., 2]
        q = np.pad(a, 1, constant_values=-1)
        alone = np.ones(a.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    alone &= q[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] != a
        for y, x in zip(*np.where(alone)):
            near = p.p[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].reshape(-1, 3)
            code = near @ np.array((64, 8, 1))
            v, n = np.unique(code[code != a[y, x]], return_counts=True)
            c = int(v[np.argmax(n)])
            p.p[y, x] = (c >> 6, c >> 3 & 7, c & 7)


# ---------------------------------------------------------------- the sky
def sky(p, rp, hz, stretch=110, wave=0.12):
    """Bands of colour from the top to the horizon."""
    v = YY / hz + (p.noise(stretch, 6, 2) - 0.5) * wave
    p.tones(YY < hz + 26, np.clip(v, 0, 0.999), rp)


def cloud(p, y, bumps, c, flat=1):
    """A cloud with its flat foot at y. bumps: (x, half width, height)."""
    top = np.full(W, 999.0)
    x = np.arange(W)
    for cx, r, h in bumps:
        e = 1 - ((x - cx) / r) ** 2
        top = np.where(e > 0, np.minimum(top, y - h * np.sqrt(np.clip(e, 0, None))), top)
    top = np.rint(top)
    deep = y - top
    low = y + np.where(deep > 3, flat, 0) * ((x // 9) % 2)
    m = (YY >= top) & (YY <= low)
    d = YY - top
    for k, lim in enumerate((99, 5, 2) if len(c) == 3 else (99, 9, 5, 2)):
        p.mask(m & (d < lim), c[k])


def bar(p, y, x0, x1, c, thick=2):
    """A long thin cloud, lit on its upper edge."""
    for x in range(max(x0, 0), min(x1, W)):
        t = thick if min(x - x0, x1 - x) > 7 else 1
        for k in range(t):
            p.put(x, y + k, c[-1] if k == 0 and t > 1 else c[0])


def embers(p, pts, c=(6, 3, 1)):
    for x, y in pts:
        p.put(x, y, c)


# ---------------------------------------------------------------- what is far away
def mountains(p, pts, rp, snow=None, foot=None, grain=(16, 22), light=2.6):
    """A range through the points, with the light from the left."""
    y = line(pts)
    n = p.noise(*grain, 3)
    slope = np.gradient(np.convolve(np.pad(y, 4, 'edge'), np.ones(5) / 5, 'same')[4:-4])
    relief = np.roll(n, -2, 1) - np.roll(n, 2, 1)
    v = 0.5 - relief * light + np.clip(-slope, -0.7, 0.7)[None, :] * np.clip(1.2 - (YY - y) / 30, 0, 1) * 0.45
    m = YY >= y
    if foot is not None:
        m &= YY < foot
    p.tones(m, np.clip(v, 0, 0.999), rp)
    if snow is not None:
        amount, dark, lit = snow
        s = m & (YY - y < amount * (0.35 + 1.3 * n)) & (v > 0.18)
        p.mask(s, dark)
        p.mask(s & (v > 0.45), lit)
    return y


def far_plain(p, rp, trees, y0=Y0 + 32):
    """Level fields as far as the horizon, with low woods on it. trees: (left, right)."""
    m = (YY >= y0) & (YY < HZ + 8)
    v = 0.86 - 0.42 * (YY - y0) / 18 + (p.noise(90, 3, 2) - 0.5) * 0.7
    p.tones(m, np.clip(v, 0.3, 0.999), rp)
    for a, z in trees:
        for x in range(a, z):
            h = 1 + (min(x - a, z - x) > 3) + ((x * 5 // 7) % 5 > 2)
            p.rect(x, y0 - min(h, 2), 1, min(h, 2) + 1, rp[1])
            p.rect(x, y0 + 1, 1, 1, rp[0])


def far_ice(p, rp, drifts, y0=Y0 + 32):
    """A sheet of ice as far as the horizon. drifts: (left, right, y)."""
    m = (YY >= y0) & (YY < HZ + 8)
    v = 0.52 + 0.3 * (YY - y0) / 16 + (p.noise(80, 4, 2) - 0.5) * 0.6
    p.tones(m, np.clip(v, 0.1, 0.9), rp)
    p.rect(0, y0, W, 1, rp[-1])
    for a, z, y in drifts:
        for x in range(a, z):
            u = y - int(2.6 * np.sin(np.pi * (x - a) / (z - a)))
            p.put(x, u, rp[-1])
            if min(x - a, z - x) > 4:
                p.rect(x, u + 1, 1, y - u + 1, rp[1])


def far_lake(p, rp, y0=Y0 + 32):
    """Open water as far as the horizon."""
    m = (YY >= y0) & (YY < HZ + 8)
    v = 0.66 - 0.4 * (YY - y0) / 16 + (p.noise(44, 3, 3) - 0.5) * 0.6
    p.tones(m, np.clip(v, 0.1, 0.8), rp)
    p.rect(0, y0, W, 1, rp[-2])
    for _ in range(64):
        y = y0 + 2 + int(13 * p.r.rand())
        x, n = p.r.randint(W), 4 + (y - y0) // 3 + p.r.randint(6)
        p.rect(x, y, n, 1, rp[-1] if p.r.rand() < 0.35 else rp[-3])


# ---------------------------------------------------------------- the marsh
def ground(p, m, rp, lo, hi, sx=54, sy=6):
    n = p.noise(sx, sy, 3)
    p.tones(m, np.clip(lo + (hi - lo) * n, 0, 0.999), rp)


def tuft(p, x, y, h, rp, lean=0):
    """Blades from one root."""
    top = min(len(rp) - 1, 2 + h)
    for q, (dx, k) in enumerate(((-1, h - 1), (0, h), (1, h - 2))):
        for j in range(max(k, 1)):
            p.put(x + dx + (dx * j) // 3 + lean * j // 4, y - j, rp[top if j > k // 2 else max(top - 2, 1)])


def tufts(p, y0, y1, rp, count, size=(2, 4), keep=None):
    for _ in range(count):
        x, y = p.r.randint(W), p.r.randint(y0, y1)
        if keep is None or keep[min(y, H - 1), x]:
            tuft(p, x, y, p.r.randint(*size), rp, p.r.randint(-1, 2))


def glints(p, rp, dark, count):
    """Threads of water in the far wet ground."""
    for _ in range(count):
        y = HZ + 1 + int(13 * p.r.rand() ** 1.6)
        x, n = p.r.randint(-6, W), p.r.randint(6, 12 + (y - HZ) * 2)
        p.rect(x, y, n, 1, rp[-3])
        p.rect(x + 3, y + 1, n - 2, 1, rp[-4])
        p.rect(x + 1, y - 1, n - 3, 1, dark)


def bank(p, y, leaf, earth):
    """The wavy bank: a lit edge of grass, the cut earth under it and its shadow."""
    d = YY - y
    deep = 2 + ((np.arange(W) // 7) % 3 == 0)
    p.mask((d >= -1) & (d < 1), leaf[-2])
    p.mask((d >= 1) & (d < 1 + deep), earth[2])
    p.mask((d >= 1 + deep) & (d < 2 + deep), leaf[1])


def pool_mask(pool):
    m = np.zeros((H, W), bool)
    ys, a, z = zip(*pool)
    for y in range(ys[0], ys[-1] + 1):
        i = 2 if y in (ys[0], ys[-1]) else 0
        m[y, max(int(np.interp(y, ys, a)) + i, 0):max(int(np.interp(y, ys, z)) - i, 0)] = True
    return m


def pools(p, shapes, wa, leaf, earth):
    """Still water: a dark far edge, the sky in it, and wet mud at the near side."""
    al = np.zeros((H, W), bool)
    for s in shapes:
        al |= pool_mask(s)
    grow = lambda m, dx, dy: np.roll(np.roll(m, dx, 1), dy, 0)
    mud = al | grow(al, 0, 1) | grow(al, 0, -1) | grow(al, 1, 0) | grow(al, -1, 0) | grow(al, 2, 0) | grow(al, -2, 0) | grow(al, 0, -2)
    p.mask(mud, earth[1])
    p.mask(grow(al, 0, 1) & ~al, earth[3])
    n = p.noise(30, 2, 2)
    v = 0.3 + 0.3 * (YY - 111) / 10 + (n - 0.5) * 0.45
    p.tones(al, np.clip(v, 0.12, 0.72), wa)
    p.mask(al & ~grow(al, 0, 1), wa[1])
    for s in shapes:
        a, z = min(q[1] for q in s), max(q[2] for q in s)
        for _ in range(2 + (z - a) // 7):
            y = p.r.randint(s[0][0] + 2, s[-1][0] + 1)
            x, w = p.r.randint(a, max(z - 5, a + 1)), p.r.randint(5, 9 + (z - a) // 5)
            c = wa[-1] if p.r.rand() < 0.45 else wa[-3]
            row = np.zeros((H, W), bool)
            row[y, max(x, 0):max(x + w, 0)] = True
            p.mask(row & al, c)
    return al


def reeds(p, x, y, n, h, leaf, head):
    """A clump of n reeds with its root at y."""
    for k in range(n):
        q = x + k * 2 + (k * 3 % 2)
        t = h - abs(k - n // 2) - (k * 5 % 3)
        s = (k > n // 2) - (k < n // 2 - 1)
        for j in range(t):
            p.put(q + (s if j > t * 2 // 3 else 0), y - j + k % 2, leaf[-4 if j < t // 3 else -3 + (k % 2)])
        if k % 2 == 0:
            p.rect(q + s, y - t - 2, 1, 4, head)
    p.rect(x - 1, y + 1, n * 2 + 1, 1, leaf[1])


def road(p, fore, earth, seed=0):
    """The road, from its straight far edge to the wavy near one."""
    x = np.arange(W)
    a = ROAD + ((x + seed * 37) // 46) % 2
    m = (YY >= a) & (YY < fore)
    v = 0.52 + 0.55 * (p.noise(64, 3, 2) - 0.5)
    p.tones(m, np.clip(v, 0.3, 0.8), earth)
    p.mask((YY >= a) & (YY < a + 1), earth[1])
    for q, w in ((8, 90.), (16, 70.)):                      # the ruts of carts
        t = np.rint(ROAD + q + 1.2 * np.sin((x + seed * 29) / w * 6.28))
        p.mask((YY == t), earth[1])
        p.mask((YY == t + 1), earth[-2])
    p.mask((YY >= fore - 1) & (YY < fore), earth[-1])
    p.mask((YY >= fore) & (YY < fore + 1), earth[0])
    for _ in range(15):
        u, w = p.r.randint(W), p.r.randint(ROAD + 3, ROAD + 19)
        p.rect(u, w, 2, 1, earth[-1])
        p.rect(u, w + 1, 3, 1, earth[1])


def near_bank(p, fore, leaf, earth):
    """The edge of the ground nearest to us, where there is no road."""
    d = YY - fore
    p.mask((d >= -1) & (d < 1), leaf[-2])
    p.mask((d >= 1) & (d < 3), earth[2])
    p.mask((d >= 3) & (d < 4), leaf[0])


def marsh(p, leaf, wa, earth, bank_pts, fore_pts, pool_list, reed_list, head, has_road=True, seed=0,
          far=(0.3, 0.86), mid=(0.12, 0.7), front=(0.22, 0.72), wet=22, flowers=None):
    """All the ground, from the far edge of the marsh to the foot of the picture. reed_list: (x, y, number, height)."""
    y1, y2 = line(bank_pts), line(fore_pts)
    ground(p, YY >= HZ, leaf, *far, 60, 4)
    p.rect(0, HZ, W, 1, leaf[2])
    glints(p, wa, leaf[1], wet)
    tufts(p, HZ + 10, HZ + 24, leaf, 60, (2, 4))
    ground(p, YY >= y1, leaf, *mid, 44, 5)
    bank(p, y1, leaf, earth)
    ground(p, YY >= GROUND - 2 + np.rint(1.4 * np.sin(np.arange(W) / 17 + seed)), leaf, *front, 60, 5)
    al = pools(p, pool_list, wa, leaf, earth)
    tufts(p, int(Y0 + 82), GROUND, leaf, 70, (2, 5), ~al)
    if has_road:
        road(p, y2, earth, seed)
        ground(p, YY >= y2 + 1, leaf, 0.2, 0.75, 40, 4)
        tufts(p, GROUND + 3, ROAD + 1, leaf, 22, (2, 4))
    else:
        tufts(p, GROUND + 3, Y0 + 122, leaf, 60, (2, 4))
        ground(p, YY >= y2, leaf, 0.12, 0.62, 40, 4)
        near_bank(p, y2, leaf, earth)
    tidy(p)
    for x, y, n, h in reed_list:
        reeds(p, x, y, n, h, leaf, head)
    for x in range(4, W, 13):                               # grass on the nearest edge
        u = x + (x * 7 + seed * 5) % 9
        tuft(p, u, int(y2[min(u, W - 1)]) + 5 + (x + seed) % 4, 3 + (x // 13 * 2 + seed) % 3, leaf, (x % 3) - 1)
    tidy(p, 3)
    for x, y, c in flowers or ():
        p.rect(x, y, 2, 1, c)


# ---------------------------------------------------------------- huts
WALL = {
    'char': ramp((0, 0, 0), (1, 0, 0), (2, 1, 1), (4, 2, 1), n=7),
    'gold': np.array([(2, 1, 0), (3, 2, 0), (4, 3, 0), (5, 4, 0), (6, 5, 1), (7, 6, 2), (7, 6, 3)]),
    'sand': ramp((3, 2, 1), (5, 4, 1), (6, 5, 2), (7, 6, 4), n=7),
    'pale': ramp((3, 3, 4), (5, 5, 5), (6, 6, 6), (7, 7, 6), n=7),
}
ROOF = {
    'blue': ramp((0, 0, 2), (1, 1, 4), (1, 3, 5), (3, 5, 7), n=7),
    'hellblue': ramp((0, 0, 1), (0, 0, 3), (1, 1, 4), (3, 2, 5), n=7),
    'dark': ramp((0, 0, 0), (0, 0, 1), (1, 1, 2), (2, 2, 4), n=7),
    'char': ramp((0, 0, 0), (1, 0, 1), (2, 1, 1), (3, 2, 2), n=7),
}
RIM = {'blue': (4, 6, 7), 'hellblue': (4, 3, 6), 'dark': (1, 3, 6), 'char': (4, 2, 2)}


def walls(p, x, y, w, h, kind, rp, post):
    for i in range(w):
        side = 0.34 * max(i / w - 0.62, 0) / 0.38
        for j in range(h):
            if kind == 'planks':
                v = 0.6 + 0.07 * ((i // 5 * 7) % 3 - 1) - (0.26 if i % 5 == 4 else 0) + (0.1 if i % 5 == 0 else 0)
            elif kind == 'logs':
                v = (0.84, 0.66, 0.5, 0.2)[j % 4] + 0.06 * (((i + j // 4 * 13) // 17) % 2)
            else:
                v = 0.74 + 0.08 * (((i + 9) // 13 + j // 6) % 2)
            v -= side + (0.3 if j < 2 else 0)
            p.put(x + i, y + j, rp[int(np.clip(v, 0, 0.99) * len(rp))])
    if kind == 'frame':
        for i in list(range(0, w - 4, 14)) + [w - 2]:
            p.rect(x + i, y, 1, h, post[1]); p.rect(x + i + 1, y, 1, h, post[0])
    for i in (0, w - 1):                                    # the corner posts
        p.rect(x + i, y, 1, h, post[1] if i == 0 else post[0])
    p.rect(x, y + h - 2, w, 1, post[1])
    p.rect(x, y + h - 1, w, 1, post[0])


def roof(p, x, y, w, h, rp, rim, course=4):
    """Courses of shingles between the ridge at y and the eaves."""
    for j in range(h):
        inset = max(0, 3 - j) if h > 11 else max(0, 2 - j)
        for i in range(-2 + inset, w + 2 - inset):
            c = j // course
            s = (i + 2 + c * 3)
            v = 0.62 + 0.12 * ((s // 6 * 5 + c * 2) % 3 - 1) - 0.3 * i / w
            if j % course == course - 1 or s % 6 == 5:
                v -= 0.24
            elif j % course == 0:
                v += 0.1
            p.put(x + i, y + j, rp[int(np.clip(v, 0, 0.99) * len(rp))])
    p.rect(x + 1, y, w - 2, 1, rim)
    p.rect(x - 2, y + h - 1, w + 4, 1, rp[0])
    p.rect(x - 2, y + h - 3, 1, 2, rim)


def smoke(p, x, y, c, lean=1, tall=18):
    """A thin column of smoke that widens."""
    for k in range(tall):
        q = x + int(round(1.1 * np.sin(k / 4.5))) + lean * k // 6
        p.rect(q, y - k, (1 if k >= tall - 3 else 2) + (4 < k < tall - 4), 1, c[k * len(c) // tall])


def chimney(p, x, y, hell, top=7):
    rp = b.STONE[2 if hell else 56]
    for j in range(top):
        p.rect(x, y - top + j, 2, 1, rp[4 if j % 3 else 5])
        p.rect(x + 2, y - top + j, 3, 1, rp[3 if j % 3 else 2])
    p.rect(x - 1, y - top, 7, 1, rp[-1])
    p.rect(x - 1, y - top + 1, 7, 1, rp[1])


def pane(p, x, y, w, h, lit, frame, kind='square'):
    """A small window of w by h with its frame. kind: square, arch or point."""
    for j in range(-1, h + 1):
        for i in range(-1, w + 1):
            cut = {'square': 0, 'arch': 1, 'point': 2}[kind]
            gone = max(cut - j, 0)
            if not gone <= i + 1 <= w + 1 - gone:
                continue
            edge = i in (-1, w) or j in (-1, h) or (cut and (i < cut - j or i >= w - (cut - j)))
            if edge:
                c = frame[1] if i < w // 2 else frame[0]
            elif lit:
                c = (7, 7, 3) if abs(i - (w - 1) / 2) < 1.1 and j > h // 3 else (7, 5, 0) if j > 0 else (6, 3, 0)
            else:
                c = (0, 0, 1) if j < h - 2 else (1, 1, 3)
            p.put(x + i, y + j, c)
    if kind == 'square' and h > 5:
        p.rect(x, y + h // 2, w, 1, frame[0])


DOOR = {
    'bone': ramp((2, 1, 1), (4, 3, 3), (6, 5, 4), (7, 6, 5), n=6),
    'pale': ramp((2, 2, 3), (4, 4, 4), (6, 6, 5), (7, 7, 6), n=6),
    'oak': b.WOOD[1:7],
}


def door(p, col, rp, studs, frame):
    """A door of one column by two rows."""
    x, y = X0 + col * 8, Y0 + 80
    p.rect(x - 1, y - 1, 10, 17, frame[0])
    p.rect(x - 1, y - 1, 1, 17, frame[1])
    p.rect(x - 1, y - 1, 10, 1, frame[1])
    for i in range(8):
        p.rect(x + i, y, 1, 16, rp[(4, 4, 3, 1, 4, 3, 3, 1)[i]])
    if studs:
        for j in (3, 8, 13):
            p.rect(x, y + j, 8, 1, rp[1])
            for i in (1, 5):
                p.rect(x + i, y + j - 1, 2, 1, rp[-1])
    else:
        p.rect(x, y + 3, 8, 1, b.IRON[2])
        p.rect(x, y + 12, 8, 1, b.IRON[2])
    p.rect(x + 5, y + 9, 2, 1, (7, 6, 1))
    p.rect(x - 2, y + 15, 12, 1, frame[1])


def hut(p, row, col, h, w, rh, wall, roofing, style='planks', hell=True, stack=0.75, lean=1, smoke_c=None, post=None):
    """A hut on its cells. rh: the rows that are roof. stack: where the chimney is, 0 to 1."""
    x, y, pw = X0 + col * 8, Y0 + row * 8, w * 8
    post = post or (((1, 0, 0), (5, 1, 0)) if hell else (tuple(b.WOOD[1]), tuple(b.WOOD[4])))
    if stack is not None:
        cx = x + int(pw * stack)
        smoke(p, cx + 1, y - 9, smoke_c or ([(3, 1, 1), (2, 1, 1)] if hell else [(6, 6, 6), (6, 6, 7)]), lean)
        chimney(p, cx, y, hell)
    walls(p, x, y + rh * 8, pw, (h - rh) * 8, style, WALL[wall], post)
    roof(p, x, y - 2, pw, rh * 8 + 3, ROOF[roofing], RIM[roofing], 4 if rh > 1 else 3)
    p.rect(x - 1, GROUND, pw + 3, 1, (0, 1, 0) if hell else (0, 1, 1))
    tidy(p, 3)


# ---------------------------------------------------------------- castles
def stone(name, rp):
    b.STONE[name] = rp
    return name


def tower(p, row, col, h, w, hue):
    rp = b.STONE[hue]
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    b.stones(p, x, y, pw, ph, rp)
    p.rect(x + pw, y + 4, 1, ph - 4, rp[0])
    for k in range(pw):                                     # the wet foot of the wall
        d = 2 + (k // 5 * 3 % 4 > 1)
        p.rect(x + k, y + ph - d, 1, d, rp[1])
    p.rect(x, y + ph - 1, pw, 1, rp[0])


def gate(p, col, kind, hue, leaf, dark=(0, 0, 0)):
    """An arched gate of two columns by two rows. kind: 2 two leaves, 3 a portcullis."""
    rp = b.STONE[hue]
    x, y, w, h = X0 + col * 8, Y0 + 80, 16, 16
    m = b.arch(w, h, kind == 2)
    n = len(rp)
    for j in range(-3, h):
        for i in range(-3, w + 3):
            if 0 <= i < w and 0 <= j < h and m[j, i]:
                continue
            if any(0 <= i + s < w and 0 <= j + t < h and m[j + t, i + s] for s in range(-2, 3) for t in range(3)):
                seam = (j + 40) % 4 == 0 if j > 5 else (i + 40) % 4 == 0
                p.put(x + i, y + j, rp[(n - 1 if i < 8 else n - 2) - 2 * seam])
    for j in range(h):
        for i in range(w):
            if not m[j, i]:
                continue
            if kind == 3:
                c = leaf[-1] if i % 4 == 1 else leaf[2] if i % 4 == 2 else leaf[-2] if j % 4 == 2 else dark
            else:
                c = leaf[(4, 4, 3, 1)[i % 4]]
                if j % 5 == 4:
                    c = leaf[1]
                if j % 5 == 3 and i % 4 < 2:
                    c = leaf[-1]
                if i in (7, 8):
                    c = leaf[0]
            p.put(x + i, y + j, c)
    p.rect(x - 2, y + h - 1, w + 4, 1, rp[3])


def pole(p, col, row):
    """A flagpole on the battlements, without its flag."""
    x, y = X0 + col * 8, Y0 + row * 8 - 8
    p.rect(x, y - 1, 1, 17, b.IRON[1])
    p.rect(x, y - 2, 1, 2, (7, 6, 1))


def foot(p, col, w, leaf):
    """Grass at the foot of a wall."""
    for k in range(w):
        tuft(p, X0 + col * 8 + k * 8 + (k * 5) % 7, GROUND + 1, 2 + k * 3 % 2, leaf, k % 3 - 1)
