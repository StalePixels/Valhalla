"""The lakes: a wide lake with a far side and a winding near shore. Points of a line are those of the
original's drawing, (x, y) with x from -32 to 287; the picture is 32 further right and down."""
import numpy as np
from pix import *
import build as b

FAR = Y0 + 48                   # the far edge of the lake
FOOT = Y0 + 96                  # the foot of every wall


def line(pts):
    """y of the picture for each x, through the points."""
    a = np.array(pts, float)
    return np.interp(np.arange(W), a[:, 0] + X0, a[:, 1] + Y0)


def rough(p, y, size=1.0, step=3):
    """The line with small teeth."""
    n = W // step + 2
    return y + np.interp(np.arange(W), np.arange(n) * step, p.r.uniform(-size, size, n))


def down(p, m, rp, k=1):
    """Moves the pixels of mask m k steps down their ramp."""
    rp = np.asarray(rp)
    src = p.p.copy()
    for i in range(len(rp)):
        p.p[m & (src == rp[i]).all(2)] = rp[max(i - k, 0)]


# ---------------------------------------------------------------- the sky
def sky(p, rp, foot=FAR, wave=0.12, bend=1.0):
    v = np.clip(YY / foot, 0, 1) ** bend + (p.noise(90, 6, 2) - 0.5) * wave
    p.tones(YY < FAR + 2, np.clip(v, 0, 0.999), rp)


def cloud(p, y, lumps, c, flat=3):
    """Lumps are (x, width, height) over a flat foot at y. c is dark to light. The light is at the upper left."""
    xs = np.arange(W)
    top, side = np.full(W, 999.0), np.zeros(W)
    for x, w, h in lumps:
        e = 1 - ((xs - x) / (w / 2)) ** 2
        t = y - h * np.sqrt(np.clip(e, 0, None))
        new = (e > 0) & (t < top)
        side = np.where(new, (xs - x) / (w / 2), side)
        top = np.where(new, t, top)
    top = np.rint(np.where(top < 999, np.minimum(top + p.r.uniform(-0.8, 0.8, W // 5 + 1)[xs // 5], y), top))
    side = np.convolve(np.pad(side, 8, 'edge'), np.ones(17) / 17, 'valid')
    span = np.interp(xs, np.arange(0, W + 8, 8), p.r.randint(0, flat, W // 8 + 1))
    low = y + np.rint(span)
    m = (YY >= top) & (YY <= low)
    d = (YY - top) / np.maximum(low - top, 6)
    v = 1.0 - d * 0.85 - np.clip(side, -0.3, 1) * 0.28
    p.tones(m, np.clip(v, 0, 0.999), c)
    p.mask(m & (YY - top < 1) & (side < 0.55), c[-1])


def streak(p, y, x0, x1, c, h=2):
    """A thin flat cloud, thickest left of the middle, with a light upper edge."""
    for x in range(max(x0, 0), min(x1, W)):
        k = (x - x0) / (x1 - x0)
        n = int(round((h + 1) * min(k * 3.5, (1 - k) * 1.8, 1)))
        for q in range(n):
            p.put(x, y + q, c[-1] if q == 0 and n > h else c[-2] if q == 0 else c[1] if q == n - 1 else c[2])


# ---------------------------------------------------------------- the far side
def peaks(y, gap=9):
    """The tops and the dips of a line, from left to right."""
    s = np.convolve(np.pad(y, 3, 'edge'), np.ones(7) / 7, 'valid')
    tops = [x for x in range(W) if s[x] == s[max(x - gap, 0):x + gap + 1].min()]
    out = []
    for x in tops:
        if not out or x - out[-1] > gap:
            out.append(x)
    dips = [a + int(np.argmax(s[a:c])) for a, c in zip(out, out[1:])]
    return out, dips


def range_(p, y, rp, snow=None, white=((4, 5, 7), (5, 6, 7), (7, 7, 7)), foot=FAR, lean=0.5, grain=1.5, cell=(8, 34)):
    """Rock below the line y: each top has a lit side at the left and a side in the shade at the right."""
    tops, dips = peaks(y)
    n = p.noise(cell[0], cell[1], 3)
    wander = (p.noise(200, 7, 2)[:, :1] - 0.5) * 12
    side = np.zeros((H, W))
    ends = [-1] + dips + [W]
    for i, t in enumerate(tops):
        d = np.clip(YY - y[t], 0, None)
        spur = t + d * lean * (0.6 + 0.5 * (i % 3)) + wander * np.clip(d / 10, 0, 1)
        own = (XX > ends[i]) & (XX <= ends[i + 1])
        side = np.where(own, np.where(XX < spur, 1.0, -1.0), side)
    slide = np.rint((YY - Y0) * lean * 0.9).astype(int)     # gullies run down and away from the tops
    n = n[YY, np.where(side > 0, XX + slide, XX - slide) % W]
    relief = np.roll(n, -2, 1) - np.roll(n, 2, 1)
    v = 0.5 + side * 0.2 - relief * grain - 0.12 * np.clip((YY - y) / 30, 0, 1)
    m = (YY >= np.rint(y)) & (YY < foot)
    p.tones(m, np.clip(v, 0, 0.999), rp)
    if snow is not None:
        high = np.clip((FAR - y) / 36, 0.25, 1.2)
        s = m & (YY - y < snow * high * (0.3 + 1.4 * n))
        p.tones(s, np.clip(v * 1.25, 0, 0.999), white)
    return y


def wood(p, y, rp, foot=FAR):
    """A far wood of round crowns, with its tops on the line y."""
    p.mask((YY >= y + 2) & (YY < foot), rp[1])
    deep = int(foot - y.min())
    for row in range(0, deep, 5):
        spots = np.arange(-4, W + 6, 7) + p.r.randint(-2, 3, len(range(-4, W + 6, 7)))
        for x in p.r.permutation(spots):
            r = p.r.randint(4, 7)
            cy = y[min(max(x, 0), W - 1)] + r + row + (p.r.randint(-1, 3) if row else 0)
            if cy + 1 >= foot:
                continue
            u, v = XX - x, YY - cy
            m = (u * u + v * v * 1.3 <= r * r) & (YY < foot) & (YY >= y - 1)
            t = 0.64 - 0.2 * row / deep + p.r.uniform(-0.1, 0.1) - 0.42 * (u + v * 1.7) / (r * 1.5)
            p.tones(m, np.clip(t, 0.13, 0.999), rp)
    p.mask((YY >= foot - 2) & (YY < foot), rp[0])


# ---------------------------------------------------------------- the lake
def lake(p, rp, y1, tall=None, weed=None, lane=None, shine=170, dark=0.26):
    """Water from the far edge to y1. tall: how high the far side stands at each x, for its reflection.
    weed: colour of the green streaks near the shore. lane: x of the path of light on the water."""
    m = (YY >= FAR) & (YY <= y1 + 2)
    far = 1 - (YY - FAR) / (y1 - FAR)
    v = 0.22 + 0.38 * far + (p.noise(38, 3, 3) - 0.5) * 0.55
    if tall is not None:
        jag = np.repeat(p.r.randint(-4, 5, H // 2 + 1), 2)[:H]
        idx = np.clip(XX + jag[:, None], 0, W - 1)
        v -= dark * ((YY - FAR) < tall[idx] * 0.42)
    if lane is not None:
        wide = 10 + (YY - FAR) * 0.75 + np.repeat(p.r.randint(-7, 8, H), W).reshape(H, W)
        v += 0.3 * (np.abs(XX - lane) < wide) + 0.14 * (np.abs(XX - lane) < wide * 0.5)
    p.tones(m, np.clip(v, 0, 0.93 if lane is not None else 0.8), rp)
    for _ in range(shine):                                  # glints, close together far away
        k = p.r.rand() ** 1.7
        y = FAR + 1 + int((y1 - FAR - 2) * k)
        x, n = p.r.randint(-4, W), 2 + int(7 * k) + p.r.randint(4)
        if weed is not None and k > 0.35 and p.r.rand() < 0.45:
            c = weed
        else:
            c = rp[-1] if p.r.rand() < 0.3 else rp[-3]
        p.rect(x, y, n, 1, c)
    p.mask((YY == FAR), rp[-2])


def shore(p, y, foam, sand, width=3):
    """The edge of the near land: foam, wet sand and dry sand, with the top of the sand on the line y."""
    y = np.rint(y)
    bay = y - np.convolve(np.pad(y, 24, 'edge'), np.ones(49) / 49, 'valid')
    wide = np.clip(np.rint(width + bay * 0.5 + np.interp(np.arange(W), np.arange(0, W + 20, 20), p.r.uniform(-1, 1.4, W // 20 + 1))), 1, 7)
    p.mask((YY >= y - 1) & (YY < y), foam)
    p.mask((YY >= y) & (YY < y + wide), sand[-2])
    p.mask((YY >= y) & (YY < y + 1) & (wide > 3), sand[-3])
    p.mask((YY >= y + wide - 1) & (YY < y + wide) & (wide > 2), sand[-1])
    gap = p.noise(16, 60, 1)[80]
    p.mask((YY >= y - 4) & (YY < y - 3) & (gap > 0.55), foam)
    return y + wide


def meadow(p, y, rp, cell=(56, 6), lo=0.24, hi=0.8):
    """Grass from the line y to the foot of the picture, in long flat patches, with a dark lip."""
    n = p.noise(*cell, 3)
    p.tones(YY >= y, np.clip(lo + (hi - lo) * n, 0, 0.999), rp)
    p.mask((YY >= y) & (YY < y + 1), rp[2])


def tuft(p, x, y, h, rp, lean=0, base=2):
    for q in range(-1, 2):
        for k in range(max(h - abs(q) * 2, 2)):
            p.put(x + q + (q * k) // 3 + lean * k // 4, y - k, rp[min(len(rp) - 1, base + k)])


def turf(p, y, rp, count=150):
    """Short tufts all over the grass below the line y."""
    for _ in range(count):
        x = p.r.randint(W)
        v = p.r.randint(int(y[x]) + 4, H)
        tuft(p, x, v, p.r.randint(2, 4), rp, p.r.randint(-1, 2))


def front(p, rp, count=46):
    """Tall grass along the lower edge."""
    for _ in range(count):
        x, h = p.r.randint(W), p.r.randint(5, 12)
        lean = p.r.randint(-2, 3)
        for q in (-2, 0, 2):
            n = h - abs(q) - p.r.randint(3)
            for k in range(n):
                p.put(x + q + (q + lean) * k // 7, H - 1 - k, rp[0 if k < n // 2 else 1 if k < n - 2 else 3])


def flowers(p, spots, colours):
    """Flowers in small groups around the spots (x, y) of the original."""
    for i, (x, y) in enumerate(spots):
        for _ in range(4):
            u, v = x + X0 + p.r.randint(-9, 10), y + Y0 + p.r.randint(-3, 4)
            p.rect(u, v, 2, 1, colours[i % len(colours)])


def reeds(p, spots, rp, head=(3, 2, 0)):
    """Reeds at the water, (x, y) of the foot."""
    for x, y in spots:
        for q in range(7):
            u, h = x + X0 + q * 2 - 6 + p.r.randint(2), p.r.randint(6, 13)
            bend = p.r.randint(-1, 2)
            for k in range(h):
                p.put(u + bend * k // 6, y + Y0 - k, rp[2 + k * 3 // h])
            if q % 3 == 1:
                p.rect(u + bend * h // 6, y + Y0 - h - 2, 1, 3, head)


def rocks(p, spots, rp, foam=None):
    """Boulders, (x, y of the foot, radius)."""
    for x, y, r in spots:
        x, y = x + X0, y + Y0
        for j in range(r):
            half = int(round(r * 1.3 * np.sqrt(1 - (1 - (j + 1) / r) ** 2 * 0.9)))
            for i in range(-half, half + 1):
                t = 0.86 - 0.55 * (i + half) / (2 * half + 1) - 0.3 * j / r
                p.put(x + i, y - r + j, rp[int(np.clip(t, 0, 0.99) * len(rp))])
        if foam is not None:
            p.rect(x - r - 1, y, 2 * r + 4, 1, foam)


# ---------------------------------------------------------------- walls
def tower(p, t, hue):
    row, col, h, w = t[:4]
    rp = b.STONE[hue]
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    b.stones(p, x, y, pw, ph, rp)
    p.rect(x + pw - 1, y, 1, ph, rp[0])
    p.rect(x, y + ph - 3, pw, 1, rp[-3])                    # the plinth
    p.rect(x, y + ph - 2, pw, 2, rp[1])


def cast(p, x, y0, y1, w, rp):
    """The shadow of a tower on the wall at its right, from column x of the picture."""
    m = (XX >= x) & (XX < x + np.clip((YY - y0) * 0.7, 0, w)) & (YY >= y0) & (YY < y1)
    down(p, m, rp, 2)


def opening(w, h, shape):
    """True inside an opening: 'square', 'round' or 'lancet'."""
    m = np.ones((h, w), bool)
    c = (w - 1) / 2
    for i in range(w):
        u = abs(i - c)
        cut = 0 if shape == 'square' else u * 1.5 if shape == 'lancet' else (w / 2) - np.sqrt(max((w / 2) ** 2 - u * u, 0))
        m[:int(round(cut)), i] = False
    return m


def window(p, x, y, w, h, shape, hue, lit=False, bars=()):
    """An opening of w by h with its left upper corner at (x, y) of the original, in a frame of pale stone."""
    rp = b.STONE[hue]
    x, y = x + X0, y + Y0
    m = np.pad(opening(w, h, shape), 1)
    near = m.copy()
    near[:-1] |= m[1:]
    near[:, :-1] |= m[:, 1:]
    near[:, 1:] |= m[:, :-1]
    for j in range(h + 2):
        for i in range(w + 2):
            if m[j, i]:
                if lit:
                    c = (7, 6, 1) if w < 4 or abs(i - (w + 1) / 2) < 1.2 and j > h // 3 else (7, 3, 0)
                else:
                    c = (0, 0, 1) if i < w else (1, 1, 3)
                if (i - 1, None) in bars or (None, j - 1) in bars:
                    c = (2, 0, 0) if lit else (3, 3, 4)
                p.put(x + i - 1, y + j - 1, c)
            elif near[j, i]:
                p.put(x + i - 1, y + j - 1, rp[-1] if i <= w // 2 else rp[3])
    p.rect(x - 1, y + h, w + 2, 1, rp[-1])
    p.rect(x, y + h + 1, w + 2, 1, rp[1])


def tall_window(p, c):
    window(p, c * 8 + 2, 42, 5, 12, 'lancet', 56, bars=((2, None),))


def barred_window(p, c):
    window(p, c * 8 + 2, 42, 5, 12, 'square', 56, bars=((None, 3), (None, 7)))


def surround(p, x, y, m, rp):
    """Blocks of pale stone around an opening."""
    h, w = m.shape
    for j in range(-3, h):
        for i in range(-3, w + 3):
            if 0 <= i < w and 0 <= j < h and m[j, i]:
                continue
            if m[max(j, 0):max(j + 4, 0), max(i - 2, 0):max(i + 3, 0)].any():
                k = 1 if i < w // 2 else 2
                if (j + 3) % 4 == 3 if j > 5 else (i + 3) % 4 == 3:
                    k += 2
                p.put(x + i, y + j, rp[-k])


def gate(p, c, kind):
    """1: a door of planks. 2: two leaves with studs under an arch. 3: a portcullis with its chains."""
    rp, wd, ir = b.STONE[56], b.WOOD, b.IRON
    x, y = X0 + c * 8, Y0 + 80
    m = opening(16, 16, 'square' if kind == 1 else 'round')
    surround(p, x, y, m, rp)
    for j in range(16):
        for i in range(16):
            if not m[j, i]:
                continue
            inner = i in (0, 15) or j == 0 or not m[max(j - 1, 0), i]
            if kind == 3:
                q = (0, 0, 1) if j < 11 else (1, 1, 2)
                if i % 4 == 3:
                    q = wd[5]
                elif i % 4 == 0 and i:
                    q = wd[2]
                if j % 4 == 2:
                    q = wd[6]
                elif j % 4 == 3 and i % 4 != 3:
                    q = wd[1]
            else:
                q = wd[(5, 4, 4, 1)[i % 4]] if kind == 1 else wd[(5, 4, 5, 2)[i % 4]]
                if kind == 1 and j in (4, 12) and i < 11:
                    q = ir[4]
                if kind == 1 and j in (5, 13) and i < 11:
                    q = wd[1]
                if kind == 2 and j in (6, 11):
                    q = ir[3]
                if kind == 2 and i in (7, 8):
                    q = wd[0]
            if inner:
                q = wd[0]
            p.put(x + i, y + j, q)
    if kind == 1:
        p.rect(x + 12, y + 8, 2, 2, (7, 6, 1))
    if kind == 2:
        p.rect(x + 5, y + 8, 1, 2, (7, 6, 1))
        p.rect(x + 10, y + 8, 1, 2, (7, 6, 1))
    if kind == 3:
        for i in (1, 14):
            p.rect(x + i, y - 8, 1, 6, ir[1])
            p.rect(x + i + 1, y - 8, 1, 6, ir[4])
    p.rect(x - 2, y + 16, 20, 1, rp[4])                     # the step
    p.rect(x - 1, y + 15, 18, 1, rp[5])


def pole(p, x, y0, y1):
    """The pole of a flag, in points of the original."""
    p.rect(x + X0, y0 + Y0, 1, y1 - y0, b.IRON[1])
    p.rect(x + X0, y0 + Y0 - 2, 1, 2, (7, 6, 1))


def shade(p, x0, x1, rp):
    """The shadow of a building on the grass, to the right of it."""
    m = (YY >= FOOT) & (YY < FOOT + 4) & (XX >= x0 + X0 + (YY - FOOT) * 2) & (XX < x1 + X0 + (YY - FOOT) * 3)
    down(p, m, rp, 2)


def hut(p, t, wall, beam, roof, stone, smoke):
    """A hut with its walls on the original's box and a roof that hangs over by 2 pixels."""
    row, col, h, w = t[:4]
    x, y, pw, ph = X0 + col * 8, Y0 + row * 8, w * 8, h * 8
    cx = x + pw - 12                                        # the chimney and its smoke
    b.stones(p, cx, y - 9, 5, 9, stone, bh=3)
    p.rect(cx - 1, y - 10, 7, 1, stone[-2])
    sx = cx + 1
    for k in range(0, 20, 2):
        sx += int(p.r.randint(0, 2))
        p.rect(sx, y - 13 - k, 2 + k // 7, 2, smoke[k // 10])
    n = len(wall)
    for i in range(pw):                                     # the wall
        p.rect(x + i, y + 8, 1, ph - 8, wall[int((0.95 - 0.55 * i / pw) * n)])
    p.rect(x, y + 9, pw, 2, wall[0])
    for i in list(range(0, pw - 6, 16)) + [pw - 2]:
        p.rect(x + i, y + 8, 2, ph - 8, beam[0])
        p.rect(x + i, y + 8, 1, ph - 8, beam[1])
    p.rect(x, y + ph - 2, pw, 2, beam[0])
    for j in range(12):                                     # the roof
        inset = max(5 - j, 0)
        for i in range(-2 + inset, pw + 2 - inset):
            v = 0.8 - 0.4 * i / pw - 0.2 * (j % 3 == 2)
            if j % 3 != 2 and (i + (j // 3) * 4) % 8 == 0:
                v -= 0.14
            v = 0.97 if j == 0 else 0.05 if j == 11 else v
            p.put(x + i, y - 2 + j, roof[int(np.clip(v, 0, 0.99) * len(roof))])


# ---------------------------------------------------------------- the end
def finish(p, keep=()):
    """Gives each pixel that is alone the colour at its left, except the colours in keep."""
    for _ in range(3):
        c = p.p[..., 0] * 64 + p.p[..., 1] * 8 + p.p[..., 2]
        q = np.pad(c, 1, constant_values=-1)
        alone = np.ones(c.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    alone &= q[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] != c
        for k in keep:
            alone &= ~(p.p == k).all(2)
        near = np.roll(p.p, 1, 1)
        near[:, 0] = p.p[:, 1]
        p.p[alone] = near[alone]
    p.p = np.clip(p.p, 0, 7)
    return p
