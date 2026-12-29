"""The caves: two rows of stalactites, a wall of rock with cracks, a floor, and a dark edge in front.

A line is a list of points (x, y) of the game's screen, from x = -32 to 288. The game's (0, 0) is
(32, 32) in the picture. A location gives its lines, its colours and the kind of its rock."""
import numpy as np
from pix import W, H, X0, Y0, XX, YY, Pic, ramp

FLOOR = Y0 + 96
COLS = np.arange(W)


def line(points):
    """y in the picture for each column."""
    x, y = zip(*points)
    return np.rint(np.interp(COLS - X0, x, y) + Y0).astype(int)


def shade(p, m, v, rp):
    """The colours of ramp rp by v, 0 to 1, where m is true."""
    rp = np.asarray(rp)
    p.p[m] = rp[np.clip((v * len(rp)).astype(int), 0, len(rp) - 1)][m]


# ---------------------------------------------------------------- the light on the wall
def lamps(spots):
    """The light at each pixel, 0 to 1, of spots (x, y, width, height) of the picture."""
    g = np.zeros((H, W))
    for x, y, w, h in spots:
        g = np.maximum(g, 1 - np.hypot((XX - x) / w, (YY - y) / h))
    return np.clip(g, 0, 1)


# ---------------------------------------------------------------- the wall
def bulge(cracks):
    """The rock swells between two cracks: -1 at its left side, 1 at its right side, and the number of the swelling."""
    c = np.array([-60] + [x + X0 for x in cracks] + [W + 40])
    k = np.clip(np.searchsorted(c, COLS, 'right') - 1, 0, len(c) - 2)
    return 2 * (COLS - c[k]) / (c[k + 1] - c[k]) - 1, k


def facets(p, top, rp, light, cracks, sx=8, sy=9, rough=5.0):
    """Broken rock: flat faces with sharp edges, each with one tone."""
    r = p.r
    gx, gy = W // sx + 4, (FLOOR - top) // sy + 4
    x = (np.arange(gx)[None, :] - 1.0) * sx + r.uniform(-0.42, 0.42, (gy, gx)) * sx
    x += (np.arange(gy)[:, None] % 2) * sx * 0.5
    y = top - sy + np.arange(gy)[:, None] * sy + r.uniform(-0.42, 0.42, (gy, gx)) * sy
    u, _ = bulge(cracks)
    big = p.noise(sx * 2.6, sy * 2.6, 2)
    z = (big[np.clip(y, 0, H - 1).astype(int), np.clip(x, 0, W - 1).astype(int)] - 0.5) * rough * 5
    z += r.uniform(-1, 1, (gy, gx)) * rough * 0.36 + 10 * np.sqrt(np.clip(1 - np.interp(x, COLS, u) ** 2, 0, 1))
    v = np.zeros((H, W))
    sun = np.array((-0.62, -0.48, 0.62))
    for j in range(gy - 1):
        for i in range(gx - 1):
            q = [(j, i), (j, i + 1), (j + 1, i), (j + 1, i + 1)]
            for t in ((0, 1, 2), (1, 3, 2)) if (i + j) % 2 else ((0, 1, 3), (0, 3, 2)):
                a, b, c = (np.array((x[q[k]], y[q[k]], z[q[k]])) for k in t)
                n = np.cross(b - a, c - a)
                n /= np.sqrt((n * n).sum()) * (1 if n[2] > 0 else -1)
                x0, x1 = max(int(min(a[0], b[0], c[0])), 0), min(int(max(a[0], b[0], c[0])) + 2, W)
                y0, y1 = max(int(min(a[1], b[1], c[1])), 0), min(int(max(a[1], b[1], c[1])) + 2, H)
                if x0 >= x1 or y0 >= y1:
                    continue
                X, Y = XX[y0:y1, x0:x1], YY[y0:y1, x0:x1]
                e = [(d[0] - s[0]) * (Y - s[1]) - (d[1] - s[1]) * (X - s[0]) for s, d in ((a, b), (b, c), (c, a))]
                m = ((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0))
                v[y0:y1, x0:x1][m] = 0.08 + 0.64 * max(float(n @ sun), 0)
    shade(p, (YY >= top) & (YY < FLOOR + 2), np.clip(v + light, 0.12, 0.93), rp)


def strata(p, top, rp, light, cracks, thick=(5, 10)):
    """Rock in layers: each has a lit upper edge, a dark joint below, and steps at the cracks."""
    r = p.r
    u, k = bulge(cracks)
    drop = r.randint(-4, 5, k.max() + 2)[k]
    wave = np.rint(p.ridge(2, 4, 26, 0.5)).astype(int)
    y = top - 14
    while y < FLOOR + 8:
        h = int(r.randint(*thick))
        tone = r.uniform(-0.1, 0.1)
        x = -int(r.randint(0, 20))
        while x < W:
            w = int(r.randint(20, 74))
            slip, fold = int(r.randint(-1, 2)), r.uniform(-0.3, 0.3)
            t = tone + r.uniform(-0.07, 0.07)
            for c in range(max(x, 0), min(x + w, W)):
                y0 = y + drop[c] + wave[c] + slip
                side = u[c] + fold
                for j in range(h):
                    yy = y0 + j
                    if not top <= yy < FLOOR + 2:
                        continue
                    v = 0.44 + t - 0.11 * (side > 0.1) - 0.11 * (side > 0.6) + 0.08 * (side < -0.5) + light[yy, c]
                    if j == 0:
                        v += 0.2
                    elif j == h - 1 or c == x + w - 1 and j > h // 3:
                        v -= 0.26
                    elif j >= h - 3:
                        v -= 0.1
                    p.p[yy, c] = rp[int(np.clip(v, 0.1, 0.95) * len(rp))]
            x += w
        y += h


def columns(p, top, rp, light, cracks, wide=(7, 12)):
    """Pillars of basalt side by side: three faces for each, joints across, and broken heads."""
    r = p.r
    x = -int(r.randint(0, 6))
    n = 0
    while x < W:
        w = int(r.randint(*wide))
        a, b = max(int(w * r.uniform(0.2, 0.36)), 2), int(w * r.uniform(0.66, 0.8))
        tone = r.uniform(-0.1, 0.08) - 0.08 * (n % 2)
        head = top if n % 3 else FLOOR - int(r.randint(12, 40))
        gap, off = int(r.randint(11, 19)), int(r.randint(0, 16))
        for c in range(max(x, 0), min(x + w, W)):
            i = c - x
            face = 0.2 if i < a else 0.0 if i < b else -0.17
            for y in range(top, FLOOR + 2):
                if y < head + i // 4:
                    v = 0.2 + 0.1 * (i < a) - 0.08 * (i == w - 1)
                elif y < head + 3 + i // 4 and n % 3 == 0:
                    v = 0.7 if y > head else 0.56
                else:
                    j = (y + off + (1 if a <= i < b else 0)) % gap
                    v = 0.44 + tone + face - 0.24 * (j == 0) + 0.12 * (j == 1) - 0.24 * (i == w - 1)
                p.p[y, c] = rp[int(np.clip(v + light[y, c], 0.06, 0.95) * len(rp))]
        x += w
        n += 1


def cracks_(p, cracks, rp, glow=None):
    """A crack down the wall at each streak of the original, wide in the middle, with a lit right side."""
    r = p.r
    for c in cracks:
        x = c + X0 + 0.0
        y0, y1 = Y0 + 46 + int(r.randint(0, 6)), FLOOR - int(r.randint(0, 5))
        lean, turn = r.uniform(-0.3, 0.3), y0
        big = full = r.uniform(2.6, 5.4)
        for y in range(y0, y1):
            if y == turn:
                lean = r.uniform(-0.5, 0.5) - 0.06 * (x - c - X0)
                big = full * r.uniform(0.55, 1.15)
                turn += int(r.randint(3, 13))
            x += lean
            w = max(int(np.rint(big * min((y - y0) / 14, (y1 - y) / 9, 1))), 1)
            a = int(x - w / 2)
            p.rect(a, y, w, 1, rp[0])
            if w > 1:
                p.rect(a + w, y, 1, 1, rp[-3])
                p.rect(a - 1, y, 1, 1, rp[2])
            if glow is not None and w > 2 and y > y0 + 12:
                p.rect(a + 1, y, w - 2, 1, glow[0] if y < y1 - 22 else glow[1] if y < y1 - 9 else glow[2])
        for _ in range(2):                                  # a side crack
            s, y = (1, -1)[r.randint(2)], int(r.randint(y0 + 12, y1 - 6))
            q = c + X0 + s * 2
            for k in range(int(r.randint(3, 7))):
                p.rect(q if s > 0 else q - 1, y - k, 2, 1, rp[1])
                q += s


# ---------------------------------------------------------------- the roof
def cones(p, y, rp, dark, top=0, groove=True, foot=0.1):
    """A row of stalactites down to line y, each round, with the light from the left.
    dark is what is taken from the light at the upper end of the row."""
    r = p.r
    s = np.convolve(np.pad(y, 1, 'edge'), (0.25, 0.5, 0.25), 'valid')
    cut, up, last = [0], False, 0
    low = 0
    for x in range(1, W):                                   # the gaps between the tips
        if not up and s[x] < s[low]:
            low = x
        if not up and s[x] > s[low] + 2.5:
            cut.append(low)
            up, last = True, x
        elif up and s[x] > s[last]:
            last = x
        elif up and s[x] < s[last] - 2.5:
            up, low = False, x
    cut = sorted(set(cut)) + [W]
    for a, b in zip(cut, cut[1:]):
        if b <= a:
            continue
        tone = r.uniform(-0.05, 0.05)
        lines = sorted(r.uniform(0.2, 0.9, max((b - a) // 7, 1)))
        starts = [r.randint(-26, 2) for _ in lines]
        tip = int(y[a:b].max())
        for yy in range(top, tip):
            row = np.nonzero(y[a:b] > yy)[0]
            if not len(row):
                break
            for piece in np.split(row, np.nonzero(np.diff(row) > 1)[0] + 1):
                l, n = a + piece[0], len(piece)
                for i in range(n):
                    t = (i + 0.5) / n
                    v = 0.72 if t < 0.2 else 0.55 if t < 0.46 else 0.4 if t < 0.74 else 0.24
                    if n < 4:
                        v = 0.62 if i < n / 2 else 0.36
                    v += tone - dark * np.clip((tip - yy) / 34, 0, 1) + foot * (tip - yy < 7)
                    if groove and n > 6:
                        for g, st in zip(lines, starts):
                            if yy < tip + st and int(g * n) == i:
                                v -= 0.2
                            elif yy < tip + st and int(g * n) + 1 == i:
                                v += 0.13
                    p.p[yy, l + i] = rp[int(np.clip(v, 0, 0.99) * len(rp))]


def shadow(p, y, rp, deep=3, side=2):
    """The shadow of a row on what is behind it."""
    t = np.roll(y, side)
    t[:side] = t[side]
    p.mask((YY >= y) & (YY < t + deep), rp[0])


def roofs(p, near, far, near_rp, far_rp, wall):
    shadow(p, far, wall, 2)
    cones(p, far, far_rp, 0.0, top=20)
    m = far > near
    q = np.where(m, near, 0)
    shadow(p, np.where(m, q, far), far_rp, 2, 1)
    cones(p, near, near_rp, 0.1, top=0, foot=0.0)
    r = p.r
    for base, amp, k in ((26, 20, 0), (9, 17, 1)):          # the roof comes nearer above the picture of the game
        y, x = np.full(W, float(base)), -4
        while x < W + 8:
            w, l = int(r.randint(4, 10)), r.uniform(0.3, 1) * amp
            y = np.maximum(y, base + l * np.clip(1 - np.abs(COLS - x) / w, 0, 1) ** 1.4)
            x += int(w * r.uniform(0.9, 1.9))
        y = np.minimum(np.rint(y).astype(int), near - 4)
        rp = near_rp if k == 0 else near_rp[[0, 0, 1, 1, 2, 3, 4]]
        shadow(p, y, near_rp, 2, 1)
        cones(p, y, rp, 0.12, foot=0.06)


# ---------------------------------------------------------------- the floor and the front
def stone(p, x, y, w, h, rp):
    """A stone that lies on line y."""
    for j in range(h):
        half = w / 2 * np.sqrt(1 - ((h - 1 - j) / h) ** 2) if h > 1 else w / 2
        for i in range(int(np.ceil(-half)), int(half) + 1):
            t = (i + half) / max(2 * half, 1)
            v = (0.86 if j == 0 or t < 0.25 else 0.6 if t < 0.65 else 0.34) - 0.12 * (j == h - 1)
            p.put(x + i, y - h + 1 + j, rp[int(np.clip(v, 0, 0.99) * len(rp))])
    p.rect(int(x - w / 2) + 1, y + 1, w + 1, 1, rp[1])


def floor(p, rp, lo, hi, long=46):
    n = p.noise(long, 5, 3)
    v = lo + (hi - lo) * n
    f = FLOOR + np.rint(p.ridge(1, 2, 14, 0.6)).astype(int)
    m = YY >= f
    shade(p, m, np.clip(v, 0, 0.99), rp)
    p.mask((YY >= f) & (YY < f + 1), rp[1])
    p.mask((YY >= f + 1) & (YY < f + 2), rp[2])
    for _ in range(9):                                      # low steps in the rock of the floor
        x, y, w = int(p.r.randint(-10, W)), int(p.r.randint(FLOOR + 6, H - 14)), int(p.r.randint(14, 36))
        for k in range(w):
            yy = y + (k * 5 // w) % 3 % 2
            p.put(x + k, yy, rp[-2])
            p.put(x + k, yy + 1, rp[int(lo * len(rp))])
    for _ in range(26):                                     # broken stone along the foot of the wall
        x, w = int(p.r.randint(W)), int(p.r.randint(3, 9))
        stone(p, x, FLOOR + int(p.r.randint(0, 3)), w, max(w // 2, 2), rp)
    for _ in range(12):
        stone(p, int(p.r.randint(W)), int(p.r.randint(FLOOR + 8, H - 12)), int(p.r.randint(3, 6)), 2, rp)


def spikes(p, places, rp):
    """Stalagmites (x, height) of the picture at the foot of the wall."""
    for x, l in places:
        w = max(l * 0.62, 6)
        for j in range(l):
            half = w / 2 * (0.08 + 0.92 * (j / l) ** 1.2)
            a, b = int(np.rint(x - half)), int(np.rint(x + half))
            for c in range(a, b + 1):
                t = (c - a + 0.5) / (b - a + 1)
                v = 0.86 if t < 0.3 else 0.62 if t < 0.6 else 0.3
                p.put(c, FLOOR + 2 - l + j, rp[int(v * len(rp))])
        p.rect(int(x - w / 2), FLOOR + 2, int(w) + 4, 1, rp[1])


def front(p, edge, rp):
    """The dark rock in front of the floor, with a little light on its edge."""
    n = p.noise(18, 6, 2)
    m = YY >= edge
    p.mask(m, rp[0])
    p.mask(m & (YY > edge + 3) & (n > 0.62), rp[1])
    p.mask((YY >= edge) & (YY < edge + 1), rp[2])


# ---------------------------------------------------------------- what is its own in a cave
def crystals(p, places, c):
    """Clusters (x, y, size) with three colours, dark to light."""
    for x, y, s in places:
        for q, (lean, k) in enumerate(((-0.5, 0.7), (0.45, 0.8), (0, 1))):
            l = int(s * k)
            for j in range(l):
                a = int(np.rint(x + (q == 1) * 3 - (q == 0) * 3 + lean * j))
                w = 1 if j > l - 2 else 2
                p.put(a, y - j, c[2])
                if w > 1:
                    p.put(a + 1, y - j, c[1] if j > 1 else c[0])


def growth(p, rp, high=13, cover=0.5, clear=()):
    """Moss or lichen that climbs from the foot of the wall in clumps. It leaves free the spans (x0, x1) in clear."""
    n = p.noise(26, 6, 2)[0]
    t = FLOOR - np.clip((n - 1 + cover) / cover, 0, 1) ** 0.8 * high + p.ridge(0, 5, 3, 0.9) + 1
    for a, b in clear:
        t[a:b] = FLOOR + 9
    for x in range(W):
        y0 = int(np.rint(t[x]))
        for y in range(y0, FLOOR + 1):
            v = (y - y0) + (x // 3 * 5 + y // 2 * 3) % 7 // 3
            p.p[y, x] = rp[2] if v < 2 else rp[1] if v < 6 else rp[0]


def slit(p, x, y, frame):
    """A narrow window with two panes and a light behind it, 4 by 9 pixels at (x, y) of the game's screen."""
    x, y = x + X0, y + Y0
    p.rect(x - 2, y - 2, 8, 13, frame[1])
    p.rect(x - 2, y - 2, 7, 1, frame[-2])
    p.rect(x - 2, y - 2, 1, 12, frame[-2])
    p.rect(x - 1, y - 1, 6, 11, frame[0])
    p.rect(x, y, 4, 9, (7, 4, 0))
    p.rect(x + 1, y + 1, 2, 3, (7, 7, 3))
    p.rect(x + 1, y + 5, 2, 3, (7, 6, 1))
    p.rect(x, y + 4, 4, 1, frame[0])
    p.rect(x - 2, y + 11, 8, 1, frame[-1])


def seams(p, colour, points, cracks, thick=4):
    """A band of another stone across the wall, through points (x, y) of the picture. It breaks and steps at each crack."""
    y = np.interp(COLS, *zip(*points)) + p.ridge(2, 4, 7, 0.7)
    _, k = bulge(cracks)
    y = np.rint(y + p.r.randint(-5, 6, k.max() + 1)[k]).astype(int)
    w = np.rint(1 + thick * p.noise(12, 5, 2)[0]).astype(int)
    for x in range(W):
        for j in range(w[x] + 1):
            c = 2 if j == 0 else 0 if j == w[x] else 1
            p.p[y[x] + j, x] = colour[c]


def frost(p):
    """Ice that hangs down the wall from under the roof, in narrow sheets."""
    c = ((3, 5, 6), (5, 6, 7), (7, 7, 7))
    x = 4
    while x < W:
        w, l = int(p.r.randint(5, 13)), int(p.r.randint(10, 34))
        for i in range(w):
            k = 34 + int(l * (1 - abs(2 * i / (w - 1) - 0.8) ** 1.3 * 0.8))
            for y in range(Y0 + 20, Y0 + 20 + k):
                if 0 <= x + i < W:
                    p.p[y, x + i] = c[2] if i == 1 or y > Y0 + 18 + k else c[1] if i < w * 0.6 else c[0]
        x += w + int(p.r.randint(20, 60))


def embers(p, n, y0, y1, c=(7, 4, 0)):
    for _ in range(n):
        p.put(int(p.r.randint(W)), int(p.r.randint(y0, y1)), c)


def tidy(p, keep=None):
    """A pixel that has no neighbour of its own colour takes the colour at its left or above it."""
    for _ in range(3):
        code = (p.p * (64, 8, 1)).sum(2)
        q = np.pad(code, 1, constant_values=-1)
        same = np.zeros((H, W), int)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if a or b:
                    same += q[1 + a:H + 1 + a, 1 + b:W + 1 + b] == code
        alone = same == 0
        c = (code[:-1, :-1] == code[1:, 1:]) & (code[1:, :-1] == code[:-1, 1:]) & (code[:-1, :-1] != code[1:, :-1])
        alone[:-1, :-1] |= c
        if keep is not None:
            alone &= ~keep
        ys, xs = np.nonzero(alone)
        old = p.p.copy()
        for y, x in zip(ys, xs):
            p.p[y, x] = old[y, x - 1] if x else old[y, 1]


# ---------------------------------------------------------------- the whole
def cave(seed, near, far, edge, cracks, rock, near_rp, far_rp, wall=facets, spots=((90, 118, 90, 60), (240, 112, 90, 60)),
         base=0.0, power=0.3, glow=None, floor_rp=None, floor_tone=(0.38, 0.86), stalagmites=(), extra=None, feet=None, last=None, **kind):
    """A cave. extra(p) paints on the wall below the cracks, feet(p) over them, last(p) paints on the finished cave."""
    p = Pic(seed)
    rock = np.asarray(rock)
    a, b, e = line(near), line(far), line(edge)
    b = np.maximum(a, b)
    p.p[:] = rock[0]
    gl = lamps(spots)
    light = base + power * np.floor(gl * 5) / 5 - 0.1 * (YY < Y0 + 46 + p.ridge(6, 14, 9, 0.7))
    wall(p, Y0 + 14, rock, light, cracks, **kind)
    if extra:
        extra(p)
    cracks_(p, cracks, rock, glow)
    if feet:
        feet(p)
    roofs(p, a, b, np.asarray(near_rp), np.asarray(far_rp), rock)
    fl = rock if floor_rp is None else np.asarray(floor_rp)
    floor(p, fl, *floor_tone)
    spikes(p, stalagmites, rock)
    front(p, e, np.asarray(near_rp))
    tidy(p)
    if last:
        last(p)
    return p
