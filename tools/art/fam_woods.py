"""The plains and the forests: what their locations share.

A line is a list of points (x, y) of the game's own screen; at() moves it into the picture. The points
go from x = -32 to x = 287, because the picture is wider than the game's screen."""
import numpy as np
import build as b
from pix import *
from places import PLACES

GROUND = Y0 + 96


def at(pts):
    """The y of a line for each x of the picture."""
    x, y = zip(*pts)
    return np.interp(np.arange(W) - X0, x, y) + Y0


def rough(p, y, step=3, amp=1.0):
    """The same line with small notches."""
    k = np.arange(W // step + 3)
    d = p.r.uniform(-amp, amp, len(k))
    return y + np.interp(np.arange(W), k * step, d)


def dim(rp, by=1):
    return np.maximum(np.asarray(rp) - by, 0)


def clean(p):
    """Gives each pixel that has no equal neighbour the colour of the pixel beside it, and breaks up checkers."""
    for _ in range(3):
        a = p.p[..., 0] * 64 + p.p[..., 1] * 8 + p.p[..., 2]
        e = np.pad(a, 1, constant_values=-1)
        alone = np.ones(a.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    alone &= e[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] != a
        p.p[alone] = np.roll(p.p, 1, 1)[alone]
        a = p.p[..., 0] * 64 + p.p[..., 1] * 8 + p.p[..., 2]
        c = np.zeros(a.shape, bool)
        c[1:, 1:] = (a[:-1, :-1] == a[1:, 1:]) & (a[1:, :-1] == a[:-1, 1:]) & (a[:-1, :-1] != a[1:, :-1])
        run = c & (np.roll(c, 1, 1) | np.roll(c, 1, 0))
        p.p[run] = np.roll(p.p, 1, 1)[run]


# ---------------------------------------------------------------- the sky
def sky(p, rp, horizon, clouds, tones, wave=0.12):
    """Bands of colour down to the horizon. clouds: (x, y, [(along, radius), ...]) of the picture."""
    v = YY / horizon + (p.noise(90, 6, 2) - 0.5) * wave
    p.tones(YY < horizon + 30, np.clip(v, 0, 0.999), rp)
    for x, y, puffs in clouds:
        cloud(p, x, y, puffs, tones)


def cloud(p, x, y, puffs, c):
    top = np.full(W, 999.0)
    for dx, r in puffs:
        e = 1 - ((np.arange(W) - x - dx) / (r * 1.7)) ** 2
        top = np.where(e > 0, np.minimum(top, y - r * np.sqrt(np.clip(e, 0, None))), top)
    low = y + 1 + (np.arange(W) // 5 + x) % 2
    m, d = (YY >= top) & (YY <= low), YY - top
    p.mask(m, c[0])
    p.mask(m & (d < 5), c[1])
    p.mask(m & (d < 2), c[2])


def sparks(p, count, top, c, skip):
    """Stars or embers above the line top, clear of the colours in skip."""
    while count:
        x, y = p.r.randint(W), p.r.randint(3, 60)
        if y < top[x] - 4 and not any((p.p[y, x] == s).all() for s in skip):
            p.put(x, y, c[p.r.randint(len(c))])
            count -= 1


# ---------------------------------------------------------------- mountains
def mountain(p, y, rp, foot, snow=0, cell=(16, 22), cap=((5, 6, 7), (7, 7, 7)), rim=None):
    """A range of rock below the line y with the light from the left."""
    n = p.noise(*cell, 4)
    slope = np.gradient(np.convolve(np.pad(y, 4, 'edge'), np.ones(5) / 5, 'same')[4:-4])
    relief = np.roll(n, -2, 1) - np.roll(n, 2, 1)
    v = 0.5 - relief * 2.6 + np.clip(-slope, -0.7, 0.7)[None, :] * np.clip(1.2 - (YY - y) / 30, 0, 1) * 0.45
    m = (YY >= np.rint(y)) & (YY < foot)
    p.tones(m, np.clip(v, 0, 0.999), rp)
    d = YY - y
    if snow:
        s = m & (d < snow * (0.35 + 1.3 * n)) & (v > 0.18)
        p.mask(s, cap[0])
        p.mask(s & (v > 0.45), cap[1])
    if rim is not None:
        p.mask(m & (d < 1.5) & (v > 0.42), rim)


# ---------------------------------------------------------------- the ground
def ground(p, y, rp, folds=(), lo=0.3, hi=0.84, cell=(60, 6)):
    """Long flat patches. Each fold is a line where the land steps down to the front: a lit crest over a hollow."""
    n = p.noise(*cell, 3)
    v = lo + (hi - lo) * n
    for pts, k in folds:
        f = at(pts)
        d = YY - f
        v = np.where(d >= 0, v + k * np.clip(1 - d / 9, 0, 1), v - k * 1.1 * np.clip(1 + d / 6, 0, 1))
    calm = (YY >= 118) & (YY < 160)
    v = np.where(calm, 0.52 + (v - 0.52) * 0.72, v)
    p.tones(YY >= np.rint(y), np.clip(v, 0.02, 0.999), rp)


def tuft(p, x, y, h, rp, lean=0):
    for q in (-1, 0, 1):
        for k in range(max(h - abs(q), 1)):
            p.put(x + q + (q * k) // 3 + lean * k // 4, y - k, rp[min(len(rp) - 1, 2 + k)])


def tufts(p, y0, y1, rp, count, size=(2, 5)):
    for _ in range(count):
        tuft(p, p.r.randint(W), p.r.randint(y0, y1), p.r.randint(*size), rp, p.r.randint(-1, 2))


def tall(p, xs, rp):
    """Tall grass at the front. xs: (x, y of the tip) of the game's screen."""
    for x, y in xs:
        x, tip = x + X0, y + Y0
        for q, less, lean in ((-4, 6, -2), (-2, 2, -1), (0, 0, 0), (2, 3, 1), (4, 5, 2), (6, 8, 2)):
            t = tip + less + (x + q) % 3
            for v in range(t, H):
                f = (v - t) / (H - t)
                bend = int(round(lean * (1 - f) ** 2))
                c = rp[4] if f < 0.25 else rp[3] if f < 0.5 else rp[1]
                p.put(x + q + bend, v, c)
                if f > 0.3:
                    p.put(x + q + bend + 1, v, rp[1 if f < 0.7 else 0])


def bush(p, x, y, r, rp, n):
    """A low bush with its foot at y, with long grass round it."""
    k = (x * 5 + r) % 4
    p.rect(x - r, y + 1, 2 * r + 5, 1, rp[1])
    for q in (-r - 3, r + 3, r + 5):
        tuft(p, x + q, y + 1, 3 + (x + q) % 3, rp, 1 if q > 0 else -1)
    for dx, dy, s, up in ((r, 0, 2, -0.16), (-r + 1, 0, 2, -0.02), (r // 2, r // 2 + k % 2, 3, -0.02), (-r // 2, r // 2 + 1, 3, 0.08), (k - 2, r + k % 2, 2, 0.14)):
        q = max(r * s // 4, 1)
        blob(p, x + dx, y - q // 2 - dy, q, rp, n, up, foot=y)


def blob(p, cx, cy, r, rp, n, up=0.0, foot=H):
    """One round clump of leaves, light at its upper left."""
    x0, x1, y0, y1 = max(cx - r, 0), min(cx + r + 1, W), max(cy - r, 0), min(cy + r + 1, H, foot + 1)
    if x0 >= x1 or y0 >= y1:
        return
    u, w = XX[y0:y1, x0:x1] - cx, YY[y0:y1, x0:x1] - cy
    k = n[y0:y1, x0:x1] - 0.5
    m = u * u + w * w <= (r + 0.35 + k * 1.6) ** 2
    v = 0.52 + up - 0.32 * (u + 1.5 * w) / max(r, 1) + 0.5 * k
    i = np.clip((v * len(rp)).astype(int), 0, len(rp) - 1)
    p.p[y0:y1, x0:x1][m] = np.asarray(rp)[i][m]


# ---------------------------------------------------------------- trees
def crown(p, cx, top, rx, low, rp, n, lobes=11):
    """The leaves of a broad tree from y = top to y = low."""
    cy, ry = (top + low) / 2, (low - top) / 2
    r = max(int(min(rx, ry) * 0.52), 3)
    for a in np.linspace(0, 2 * np.pi, lobes, endpoint=False) + p.r.uniform(0, 0.6):
        q = max(r - p.r.randint(0, 3), 2)
        x = int(cx + np.cos(a) * (rx - q + p.r.randint(-1, 2)))
        y = max(int(cy + np.sin(a) * (ry - q)), int(top) + q)
        blob(p, x, y, q, rp, n, -0.2 * np.sin(a) - 0.12 * np.cos(a) - 0.1)
    for dx, dy, s, u in ((0.3, 0.2, 0.9, -0.06), (-0.35, 0.15, 0.9, 0.02), (0.15, -0.3, 0.9, 0.06), (-0.25, -0.38, 0.8, 0.12)):
        q = max(int(r * s), 2)
        blob(p, int(cx + dx * rx), max(int(cy + dy * ry), int(top) + q), q, rp, n, u)


def pine(p, x, y, h, rp, wide=0.34):
    """A pine with its foot at y: skirts of branches, each with a dark lower edge."""
    tier = max(h // 6, 4)
    for k in range(h):
        f = (k % tier) / (tier - 1)
        half = int(h * wide * (k / h) * (0.62 + 0.38 * f) + 0.5)
        for q in range(-half, half + 1):
            v = 0.62 - 0.42 * (q + half * 0.25) / max(half, 1)
            v -= 0.3 * (k % tier == 0 and k > tier) + 0.12 * (k % tier == 1 and k > tier)
            if abs(q) == half and k % tier == tier - 1:
                v -= 0.1
            p.put(x + q, y - h + k, rp[int(np.clip(v, 0, 0.99) * len(rp))])


def trunk(p, x, y0, y1, w, bark, twist=0, roots=True):
    """A trunk from y0 to its foot at y1, w wide, with roots. twist bends it."""
    n = y1 - y0
    for k in range(n):
        s = int(round(twist * np.sin(k / max(n, 1) * np.pi * 1.5)))
        out = 0 if not roots else 2 if k >= n - 1 else 1 if k >= n - 3 else 0
        for i in range(-out, w + out):
            v = 0.86 - 0.66 * (i + out) / (w + 2 * out - 1)
            if (k // 3 + i) % 5 == 0:
                v -= 0.12
            p.put(x + i + s, y0 + k, bark[int(np.clip(v, 0, 0.99) * len(bark))])


def shadow(p, x, y, w, rp):
    """The shade of a tree on the ground, away from the light."""
    p.rect(x, y, w, 1, rp[1])
    p.rect(x + 3, y + 1, w, 1, rp[1])


def wood(p, line, back, gap, floor, kind='oak', bays=()):
    """The edge of a forest. line: the tops of the trees. gap: colours of the light behind the trees, light to dark.
    bays: (x, width) where that light comes through."""
    n = p.noise(4, 3, 2)
    top = at(line)
    deep = back[0]
    p.mask((YY >= top + 5) & (YY < 118), deep)
    p.mask((YY >= 104) & (YY < 118), floor[0])
    for x in range(-4, W + 8, 9):                           # the row behind
        x += p.r.randint(-1, 2)
        t = int(round(top[min(max(x, 0), W - 1)]))
        if kind == 'pine' or kind == 'both' and (x // 9) % 3 == 0:
            pine(p, x, t + 27, 27, back, 0.36)
            pine(p, x + 5, t + 27, 25, dim(back), 0.36)
        else:
            crown(p, x, t, 9, t + 19, back, n, 6)
    for x, w in bays:                                       # light between the trees
        x += X0
        for k, c in enumerate(gap):
            for y in range(97 + k, 113 - k):
                e = w // 2 - k * 2 + (n[y, min(max(x, 0), W - 1)] > 0.5) - (y > 109) - (y < 100)
                if e > 0:
                    p.rect(x - e, y, 2 * e, 1, gap[len(gap) - 1 - k])
        q = -w // 2 + p.r.randint(2, 5)
        while q < w // 2:                                   # thin trunks far inside
            p.rect(x + q, 96, p.r.randint(1, 3), 18, back[1 + q % 2])
            q += p.r.randint(4, 9)
    edge = rough(p, np.full(W, 113.0), 4, 1.6)              # the floor of the forest, and scrub on it
    p.p[(YY >= edge)] = floor[1]
    for x in range(-2, W + 4, 7):
        x += p.r.randint(-2, 3)
        blob(p, x, 113, p.r.randint(2, 5), dim(back, 0), n, -0.16, foot=115)
    return n, top


def stand(p, trunks, top, n, front, bark, floor, kind='oak', twist=0, spread=1.0, roots=True):
    """The trees at the edge, small ones first. trunks: (x, width, y of the foot) of the game's screen."""
    for x, w, f in sorted(trunks, key=lambda t: t[2]):
        x, f = x + X0, f + Y0
        c = x + w // 2
        t = int(round(top[min(max(c, 0), W - 1)])) + {3: 5, 4: 2, 5: 0}[w]
        shadow(p, x, f, 9 + w * 2, floor)
        if kind == 'pine' or kind == 'both' and w == 4:
            trunk(p, x, f - 18, f, w, bark, 0)
            pine(p, c, 113 + (w - 3), 113 + (w - 3) - t, front, 0.32 + 0.02 * w)
        else:
            trunk(p, x, 100, f, w, bark, twist * (1 if x % 2 else -1), roots)
            for s in (-1, 1):                               # two boughs under the leaves
                for k in range(6):
                    p.rect(c + s * (k + 1), 110 - k, 2, 2, bark[3 if s < 0 else 1])
            crown(p, c, t, int((8 + 2 * w) * spread), 109 + (w == 3), front, n)


def fringe(p, line, rp):
    """Ferns and undergrowth in shadow along the front of the picture."""
    y = at(line)
    x = np.arange(W)
    y = y + np.abs((x + (y * 3).astype(int)) % 7 - 3) * 0.9 - 1.2
    m = YY >= np.rint(y)
    d = YY - np.rint(y)
    p.mask(m, rp[1])
    p.mask(m & (d < 5) & ((XX + YY // 2) % 7 < 4), rp[2])
    p.mask(m & (d < 2), rp[4])
    p.mask(m & (d >= 7), rp[0])


def road(p, rp, y0, y1):
    """A road of earth between two lines, with the ruts of carts."""
    a, c = at(y0), at(y1)
    m = (YY >= a) & (YY < c)
    p.tones(m, np.clip(0.42 + 0.5 * (p.noise(50, 3, 3) - 0.4), 0.1, 0.95), rp)
    p.mask((YY >= a) & (YY < a + 1), rp[1])
    p.mask((YY >= c - 1) & (YY < c), rp[-1])
    for q in (0.36, 0.72):
        t = np.rint(a + (c - a) * q)
        p.mask(YY == t, rp[1])
        p.mask(YY == t + 1, rp[-2])
    for _ in range(22):
        x, y = p.r.randint(W), p.r.randint(140, 156)
        p.rect(x, y, 2, 1, rp[-1])
        p.rect(x, y + 1, 3, 1, rp[1])


def flowers(p, count, y0, y1, colours):
    """Two pixels each, clear of the walls."""
    for _ in range(count):
        x, y = p.r.randint(W), p.r.randint(y0, y1)
        c = p.p[y, x]
        if c[1] > c[0] and c[1] > c[2]:
            p.rect(x, y, 2, 1, colours[p.r.randint(len(colours))])


# ---------------------------------------------------------------- huts
CHAR = ramp((0, 0, 0), (1, 0, 0), (2, 1, 1), (3, 2, 2), n=6)
BLUE = {
    'hell': ramp((0, 0, 1), (1, 1, 2), (1, 1, 4), (3, 2, 5), n=6),
    'midgard': ramp((0, 0, 2), (1, 1, 4), (1, 3, 5), (3, 5, 6), n=7),
    'asgard': ramp((0, 0, 2), (1, 1, 4), (2, 3, 6), (4, 5, 7), n=7),
}
PITCH = ramp((0, 0, 0), (1, 1, 2), (2, 2, 3), n=6)


def hut(p, h, realm, wall, roof, edge=None, post=16, plank=False, chimney=0.8, smoke=(6, 6, 6), bank=None):
    """The hut of location h. roof: its ramp. edge: the colour of the ridge and the eaves."""
    for row, col, hh, ww, _, colour, _, rh in PLACES[h]['huts']:
        x, y, pw, ph, rh = X0 + col * 8, Y0 + row * 8, ww * 8, hh * 8, rh * 8
        n = len(wall)
        beam = (CHAR[1], CHAR[4]) if colour == 2 else (b.WOOD[1], b.WOOD[4])
        for j in range(rh - 1, ph):
            for i in range(pw):
                v = 0.78 - 0.42 * max(i / pw - 0.5, 0) / 0.5 - 0.2 * (j < rh + 3)
                if plank:
                    v += (-0.24 if i % 5 == 4 else 0.08 * (i // 5 * 3 % 3 - 1))
                p.put(x + i, y + j, wall[int(np.clip(v, 0, 0.99) * n)])
        if not plank:
            for i in list(range(0, pw - 4, post)) + [pw - 2]:
                p.rect(x + i, y + rh, 2, ph - rh, beam[0])
                p.rect(x + i, y + rh, 1, ph - rh, beam[1])
        p.rect(x, y + ph - 2, pw, 2, b.STONE[2][1] if colour == 2 else b.STONE[56][2])
        for i in range(0, pw, 6):
            p.rect(x + i, y + ph - 2, 4, 1, b.STONE[2][3] if colour == 2 else b.STONE[56][4])
        cx = int(x + pw * chimney)                          # the chimney and its smoke
        b.stones(p, cx, y - 6, 5, 7, b.STONE[2 if colour == 2 else 56], bh=3)
        p.rect(cx - 1, y - 7, 7, 1, b.STONE[2 if colour == 2 else 56][-2])
        s = cx + 2
        for k in range(18):
            s += (0, 0, 1, 0, 0, -1, 1, 0, 1)[k % 9]
            p.rect(s - k // 9, y - 9 - k, 1 + k // 6, 1, smoke if k % 7 != 6 else p.p[max(y - 9 - k, 0), min(s + 5, W - 1)])
        for j in range(rh + 1):                             # the roof: courses, a lit ridge, dark eaves
            inset = max(1 - j, -2) if j < 3 else -2
            for i in range(inset, pw - inset):
                v = 0.76 - 0.3 * i / pw
                if j % 4 == 3:
                    v -= 0.26
                elif (i + (j // 4) * 3) % 7 == 0:
                    v -= 0.2
                p.put(x + i, y - 1 + j, roof[int(np.clip(v, 0, 0.99) * len(roof))])
            if j == 0:
                p.rect(x + inset, y - 1, pw - 2 * inset, 1, roof[-1] if edge is None else edge)
        p.rect(x - 2, y + rh - 1, pw + 4, 1, roof[0] if edge is None else edge)
        p.rect(x - 1, y + rh, pw + 2, 1, roof[0])
        if bank is not None:
            for i in range(-3, pw + 5, 4):
                tuft(p, x + i, y + ph, 2 + i % 3, bank)


def pane(p, col, wood=None):
    """The small window of a hut, with a fire behind it."""
    w = b.WOOD if wood is None else wood
    x, y = X0 + col * 8 + 1, Y0 + 80
    p.rect(x - 1, y - 1, 8, 9, w[1])
    p.rect(x - 1, y + 8, 8, 1, w[-2])
    p.rect(x, y, 6, 7, (7, 4, 0))
    p.rect(x + 1, y + 2, 4, 5, (7, 6, 1))
    p.rect(x + 2, y + 4, 2, 3, (7, 7, 4))
    p.rect(x + 2, y, 1, 7, w[1])
    p.rect(x, y + 3, 6, 1, w[1])


def door(p, col, boards, frame):
    """A door of one column by two rows."""
    x, y = X0 + col * 8, Y0 + 80
    p.rect(x - 1, y - 1, 10, 17, frame[1])
    p.rect(x - 1, y - 1, 9, 1, frame[-2])
    p.rect(x - 1, y - 1, 1, 17, frame[-3])
    for i in range(8):
        p.rect(x + i, y, 1, 16, boards[-1 if i < 2 else -2 if i < 5 else -3])
    for i in (2, 5):
        p.rect(x + i, y, 1, 16, boards[1])
    for j in (3, 11):
        p.rect(x, y + j, 7, 1, b.IRON[1])
    p.rect(x + 6, y + 7, 1, 2, b.IRON[0])
    p.rect(x - 2, y + 16, 12, 1, b.STONE[56][4])


# ---------------------------------------------------------------- castles
def castle(p, h, grass):
    """The towers, the wall between them, the gate and the windows of location h."""
    d = PLACES[h]
    for t in d['castle']:
        b.tower(p, t, d['hue'])
    for t in d['battle']:
        b.battle(p, t, d['hue'])
    for c in d['win']:
        b.window(p, c, 5, 2, d['hue'], False)
    for c in d['low']:
        if not any(t[1] <= c < t[1] + t[3] for t in d['huts']):
            b.window(p, c, 10, 1, d['hue'], False)
    for c, k in d['gate']:
        b.gate(p, c, k, d['hue'])
    for c, r in d['flag']:                                  # the pole; the flag is a sprite
        x, y = X0 + c * 8, Y0 + r * 8 - 8
        p.rect(x, y - 2, 1, 12, b.IRON[1])
        p.rect(x, y - 3, 1, 2, (7, 6, 1))
    gates = [X0 + c * 8 for c, _ in d['gate']]
    for t in d['castle']:
        for k in range(t[3] * 3 // 2):
            x = X0 + t[1] * 8 + p.r.randint(t[3] * 8)
            if not any(g - 4 < x < g + 20 for g in gates):
                tuft(p, x, GROUND + 1, p.r.randint(2, 5), grass)
