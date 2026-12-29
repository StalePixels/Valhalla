"""The halls of Midgard and Asgard: three roofs, walls of stone and timber, windows, doors and hangings.

A roof and the ends of a hall are the same on both sides of the middle: XL is the distance from the
nearer side of the picture, 0 to 159. Column c of the game is x = 32 + 8c."""
import numpy as np
from pix import Pic, ramp, W, H, XX, YY

GROUND = 128
XL = np.minimum(XX, W - 1 - XX)
OAK = ramp((1, 0, 0), (2, 1, 0), (4, 2, 0), (5, 4, 1), (6, 5, 3), n=8)
EBONY = np.array([(0, 0, 0), (1, 0, 0), (2, 1, 0), (2, 1, 1), (3, 1, 0), (3, 2, 1), (4, 2, 1), (5, 3, 1)])
CHAR = ramp((0, 0, 0), (1, 0, 0), (3, 0, 0), (5, 1, 0), (7, 3, 1), n=8)
SOOT = ramp((0, 0, 0), (1, 0, 1), (2, 1, 1), (4, 1, 1), n=7)
SAND = ramp((2, 1, 0), (4, 3, 1), (6, 5, 2), (7, 6, 4), n=8)
HONEY = ramp((2, 1, 0), (4, 3, 0), (6, 5, 1), (7, 6, 3), n=8)
CHALK = ramp((1, 1, 2), (3, 3, 4), (5, 5, 5), (7, 7, 7), n=8)
PLASTER = ramp((2, 2, 2), (4, 4, 4), (6, 6, 5), (7, 7, 6), n=8)
MARBLE = ramp((1, 2, 3), (3, 4, 5), (5, 6, 6), (7, 7, 7), n=8)
ASH = ramp((1, 1, 1), (3, 3, 3), (5, 5, 5), (7, 7, 7), n=8)
GOLD = ramp((2, 0, 0), (4, 2, 0), (6, 4, 0), (7, 6, 1), (7, 7, 5), n=8)
IRON = ramp((0, 0, 1), (1, 1, 2), (3, 3, 4), (5, 6, 6), n=6)
RED = ramp((2, 0, 0), (4, 0, 0), (6, 1, 1), n=5)
BLUE = ramp((0, 0, 2), (0, 2, 4), (2, 4, 6), n=5)
GREEN = ramp((0, 1, 1), (0, 3, 1), (2, 5, 2), n=5)
FIRE = [(6, 1, 0), (7, 3, 0), (7, 5, 0), (7, 7, 3)]
NIGHT = ramp((0, 0, 1), (0, 0, 2), (1, 2, 4), n=4)
EMBER = [(4, 0, 0), (6, 1, 0), (7, 3, 0), (7, 5, 1)]


def pick(rp, v):
    return rp[int(np.clip(v, 0, 0.99) * len(rp))]


def shade(p, m, n=1):
    """The pixels of m, n steps darker."""
    p.p[m] = np.maximum(p.p[m] - n, 0)


def edges(m):
    """The pixels beside the shape m, left and above, then right and below."""
    q = np.pad(m, 1)
    left = q[1:-1, 2:] | q[2:, 1:-1] | q[2:, 2:]
    right = q[1:-1, :-2] | q[:-2, 1:-1] | q[:-2, :-2]
    return left & ~m, right & ~m


# ---------------------------------------------------------------- walls
def ashlar(p, rp, bh=8, bw=22, lo=0.5, spread=0.13, seed=0, chips=30):
    """Cut stone in level courses, with chips in it."""
    k = (GROUND - 1 - YY) // bh
    f = bh - 1 - (GROUND - 1 - YY) % bh
    u = XX + k % 2 * (bw // 2) + k * seed
    v = lo + spread * ((u // bw * 5 + k * 7) % 3 - 1)
    v = np.where((f == 0) | (u % bw == 0), v + 0.13, v)
    v = np.where((f == bh - 1) | (u % bw == bw - 1), v - 0.26, v)
    p.tones(YY < GROUND, v, rp)
    chip(p, rp, chips, lo)


def rubble(p, rp, sx=17, sy=10, lo=0.55, joint=0.2):
    """Rough stones that fit together."""
    cx, cy = [], []
    for j in range(-1, GROUND // sy + 2):
        for i in range(-1, W // sx + 2):
            cx.append((i + 0.5 * (j % 2)) * sx + p.r.uniform(-0.28, 0.28) * sx)
            cy.append(j * sy + p.r.uniform(-0.28, 0.28) * sy)
    d = ((XX[..., None] - np.array(cx)) / sx) ** 2 + ((YY[..., None] - np.array(cy)) / sy) ** 2
    ids = d.argmin(2)
    v = lo + 0.12 * (ids * 7 % 3 - 1)
    v = np.where(np.roll(ids, 1, 0) != ids, v + 0.13, v)
    v = np.where((np.roll(ids, -1, 0) != ids) | (np.roll(ids, -1, 1) != ids), joint, v)
    p.tones(YY < GROUND, v, rp)


def boards(p, rp, w=12, lo=0.55, spread=0.1):
    """Upright boards with a bead on each joint."""
    c = XX // w
    v = lo + spread * ((c * 7) % 3 - 1)
    v = np.where(XX % w == 0, v + 0.14, np.where(XX % w == w - 1, v - 0.3, v))
    p.tones(YY < GROUND, v, rp)
    for _ in range(46):
        x, y, n = p.r.randint(W // w) * w + p.r.randint(3, w - 3), p.r.randint(60, 118), p.r.randint(4, 11)
        p.rect(x, y, 1, n, pick(rp, lo - 0.16))


def chip(p, rp, n, lo):
    for _ in range(n):
        x, y = p.r.randint(W), p.r.randint(66, 122)
        p.rect(x, y, 3, 1, pick(rp, lo - 0.34)); p.rect(x + 1, y + 1, 3, 1, pick(rp, lo - 0.24))


def skirting(p, rp, h=3):
    """The foot of the wall."""
    p.rect(0, GROUND - h, W, h, rp[-3]); p.rect(0, GROUND - h, W, 1, rp[-1]); p.rect(0, GROUND - 1, W, 1, rp[1])


# ---------------------------------------------------------------- timber
def beam(p, x0, y0, x1, y1, t, rp):
    """A timber with a light upper edge and a dark lower one."""
    if abs(x1 - x0) >= abs(y1 - y0):
        if x1 < x0:
            x0, y0, x1, y1 = x1, y1, x0, y0
        d = YY - np.rint(y0 + (XX - x0) * (y1 - y0) / max(x1 - x0, 1))
        m = (XX >= x0) & (XX <= x1)
    else:
        if y1 < y0:
            x0, y0, x1, y1 = x1, y1, x0, y0
        d = XX - np.rint(x0 + (YY - y0) * (x1 - x0) / max(y1 - y0, 1))
        m = (YY >= y0) & (YY <= y1)
    n = len(rp) - 1
    p.mask(m & (d >= 0) & (d < t), rp[n // 2])
    p.mask(m & (d == 0), rp[n - 1])
    p.mask(m & (d == t - 1), rp[1])


def both(p, x0, y0, x1, y1, t, rp):
    """The same timber on both sides of the hall."""
    beam(p, x0, y0, x1, y1, t, rp)
    beam(p, W - t - x0, y0, W - t - x1, y1, t, rp)


def grain(p, x0, x1, y0, y1, rp, n):
    """Long marks of the axe in a beam."""
    for _ in range(n):
        x, y, k = p.r.randint(x0, x1 - 12), p.r.randint(y0, y1), p.r.randint(4, 13)
        p.rect(x, y, k, 1, rp[p.r.choice([1, 2, 5, 6])])


# ---------------------------------------------------------------- the roof with rafters
def open_roof(p, rp, dark=None, beyond=None):
    """Two slopes that rise to a ridge, seen from inside. The long timbers lie on the lines
    x + 2y = 143, 159, 175 and 191, the last is the top of the wall. The tie beam is at y = 55."""
    dark = rp if dark is None else dark
    c = XL + 2 * YY
    slope = c < 191
    p.mask(slope, dark[1])
    shade(p, (c >= 191) & (YY < 50))
    shade(p, (c >= 191) & (c < 199) & (YY >= 50))
    p.mask(c < 127, dark[0])
    if beyond is not None:
        beyond(p, c < 127)
    else:
        for q in (111, 95, 79):
            p.mask((c >= q - 1) & (c < q + 3), dark[1])
    for x0, y0, x1, y1 in ((1, 0, 43, 42), (43, 42, 63, 63), (51, 0, 72, 40), (72, 40, 80, 55), (105, 0, 110, 40)):
        both(p, x0 - 1, y0, x1 - 1, y1, 4, rp[:6])
    n = len(rp) - 1
    for q, up, dn in ((127, 1, 1), (143, 1, 2), (159, 1, 2), (175, 1, 2), (191, 2, 3)):
        if q == 191:                                        # the cross timbers lie over the long ones
            for x0, y0, x1, y1 in ((43, 42, 63, 63), (72, 40, 80, 55)):
                both(p, x0 - 1, y0, x1 - 1, y1, 4, rp)
        d = YY - (q - XL) // 2
        p.mask((d >= -up) & (d <= dn), rp[n // 2 + (q == 191)])
        p.mask(d == -up, rp[n - 1 - (q < 191)])
        p.mask(d == dn, rp[1])


def tie_beam(p, rp, x0=80, y=53, t=6):
    x1 = W - 1 - x0
    p.rect(x0, y, x1 - x0 + 1, t, rp[4]); p.rect(x0, y, x1 - x0 + 1, 1, rp[-1]); p.rect(x0, y + t - 1, x1 - x0 + 1, 1, rp[1])
    grain(p, x0, x1, y + 2, y + t - 1, rp, 16)
    shade(p, (XX >= x0) & (XX <= x1) & (YY >= y + t) & (YY < y + t + 2))


# ---------------------------------------------------------------- the dark ceiling with a thick beam
def dark_ceiling(p, rp, dark, rail, kind=0, step=26):
    """Dark above y = 56, with a pale rail at y = 47. A rough beam from x = 40 to 279, y = 56 to 63,
    and a bracket under each end. Outside it the dark comes down to the sides."""
    top = (YY < 56) | (XL + YY < 96)
    shade(p, (YY >= 64) & (YY < 67))
    shade(p, XL < 40)
    if kind == 0:                                           # joists that run away from us
        u = (XX - 160) / (1.7 - np.minimum(YY, 60) / 90)
        t = u % step
        v = np.where(t < 1.5, 0.52, np.where(t < step * 0.36, 0.28, np.where(t < step * 0.5, 0.02, 0.14)))
        v = np.where(np.abs(t - step * 0.75) < 0.7, 0.02, v)
    elif kind == 1:                                         # wide planks from side to side
        r = YY // 9
        v = np.where(((XX + r * 53) // 82 + r) % 3 == 0, 0.28, 0.14)
        v = np.where((YY % 9 == 8) | ((XX + r * 53) % 82 < 2), 0.0, v)
    else:                                                   # square coffers
        u = (XX - 160) / (1.7 - np.minimum(YY, 60) / 90)
        g = (YY % 23 < 4) | (u % step < 4)
        v = np.where(g, 0.32, np.where((YY % 23 < 7) | (u % step < 7), 0.02, 0.14))
    p.tones(top, v, dark)
    p.mask(top & (YY >= 56), dark[0])
    p.rect(0, 46, W, 5, dark[1]); p.rect(0, 47, W, 1, rail); p.rect(0, 48, W, 1, dark[4]); p.rect(0, 50, W, 1, dark[0])
    e = XL + YY - 96                                        # the timbers at the two sides
    p.mask((e >= -2) & (e < 6) & (XL < 40), rp[4])
    p.mask((e >= -2) & (e < 0) & (XL < 40), rp[6])
    p.mask((e >= 4) & (e < 6) & (XL < 40), rp[1])
    p.rect(40, 56, 240, 8, rp[4])                           # the thick beam
    p.rect(40, 57, 240, 1, rp[6])
    for x in range(40, 280, 6):
        p.rect(x, 56, 6, 1, rp[(5, 7, 6, 2)[p.r.randint(4)]])
    grain(p, 42, 278, 58, 62, rp, 52)
    p.rect(40, 62, 240, 1, rp[2]); p.rect(40, 63, 240, 1, rp[0])
    for j in range(8):                                      # brackets
        w = 8 - j
        p.rect(40, 64 + j, w, 1, rp[4]); p.rect(40 + w - 1, 64 + j, 1, 1, rp[1])
        p.rect(280 - w, 64 + j, w, 1, rp[4]); p.rect(280 - w, 64 + j, 1, 1, rp[6])
    for x in (40, 278):
        p.rect(x, 56, 2, 16, rp[6 if x == 40 else 2]); p.rect(x + (1 if x == 40 else 0), 57, 1, 15, rp[2])


# ---------------------------------------------------------------- the floor
def flags(p, rp, vx=160, cell=30, rows=5, lo=0.5, planks=False, spread=0.07):
    """Flags or planks in perspective, in quiet tones."""
    k = (YY - GROUND) / (H - GROUND)
    row = (np.clip(k, 0, 1) ** 0.75 * rows).astype(int)
    u = (XX - vx) / (0.55 + k * 0.8) + (0 if planks else row * 11)
    c = np.floor(u / cell).astype(int)
    v = lo + spread * ((c * 5 + (0 if planks else row * 3)) % 3 - 1) + 0.1 * k
    joint = np.floor((u + 1.2) / cell).astype(int) != c
    if not planks:
        joint |= np.roll(row, -1, 0) != row
    v = np.where(joint, v - 0.17, v)
    p.tones(YY >= GROUND, np.where(YY < GROUND + 3, v - 0.2, v), rp)


# ---------------------------------------------------------------- pillars at the sides
def pillars(p, x, y, w, rp, cap=None, bands=(), kind=0):
    """A pillar at each side, with a head at y. kind: 0 round, 1 a square carved post, 2 fluted."""
    cap = rp if cap is None else cap
    for a in (x, W - x - w):
        for i in range(w):
            t = i / (w - 1)
            v = 0.9 - 0.75 * abs(t - 0.28) / 0.72
            if kind == 1:
                v = 0.85 if i < 2 else 0.2 if i >= w - 2 else 0.52
            if kind == 2:
                v += 0.12 if i % 4 == 1 else -0.14 if i % 4 == 3 else 0
            p.rect(a + i, y, 1, GROUND - y, pick(rp, v))
        if kind == 1:                                       # lozenges, one over the other
            for q in range(y + 11, GROUND - 14, 9):
                for j in range(7):
                    k = 3 - abs(j - 3)
                    p.rect(a + w // 2 - k - 1, q + j, 2 * k + 2, 1, rp[2])
                    p.rect(a + w // 2 - k - 1, q + j, 1, 1, rp[-1])
        for q in bands:
            p.rect(a - 1, q, w + 2, 4, cap[4]); p.rect(a - 1, q, w + 2, 1, cap[-1]); p.rect(a - 1, q + 3, w + 2, 1, cap[1])
        for yy, h, o in ((y, 3, 4), (y + 3, 3, 2), (GROUND - 6, 3, 2), (GROUND - 3, 5, 4)):
            for i in range(w + 2 * o):
                p.rect(a - o + i, yy, 1, h, pick(cap, 0.92 - 0.7 * i / (w + 2 * o)))
            p.rect(a - o, yy, w + 2 * o, 1, cap[-2]); p.rect(a - o, yy + h - 1, w + 2 * o, 1, cap[1])


# ---------------------------------------------------------------- windows
def surround(p, m, rp):
    """Dressed stone round an opening, two pixels wide, light at the left."""
    for k in range(2):
        a, b = edges(m)
        p.mask(b, rp[2 + k]); p.mask(a, rp[-1 - k])
        m = m | a | b


def lancet(p, col, stone, glass, lead):
    """A pointed window of 7 by 14 with a mullion that forks in its head."""
    x, y = 32 + col * 8 + 4, 73
    m, half = np.zeros((H, W), bool), (0, 1, 2, 2) + (3,) * 10
    for j, a in enumerate(half):
        m[y + j, x - a:x + a + 1] = True
    surround(p, m, stone)
    p.mask(m, lead)
    for j in range(2, 13):
        for i in range(-half[j] + 1, half[j]):
            fork = i == 0 if j > 5 else abs(i) == 1 if j > 3 else False
            if not fork:
                p.put(x + i, y + j, glass[min(j * len(glass) // 13, len(glass) - 1)])
    p.rect(x - 5, y + 14, 11, 2, stone[-1]); p.rect(x - 5, y + 16, 11, 1, stone[1])


def slot(p, col, stone, glass, bar):
    """A window of 4 by 15 with a round head and one bar across."""
    x, y = 32 + col * 8 + 2, 73
    m = np.zeros((H, W), bool)
    m[y, x + 1:x + 3] = True
    m[y + 1:y + 15, x:x + 4] = True
    surround(p, m, stone)
    for j in range(15):
        for i in range(4):
            if m[y + j, x + i]:
                k = min(j * len(glass) // 15, len(glass) - 1)
                p.put(x + i, y + j, glass[max(k - (i == 0), 0)])
    p.rect(x, y + 4, 4, 1, bar)
    p.rect(x - 3, y + 15, 10, 2, stone[-1]); p.rect(x - 3, y + 17, 10, 1, stone[1])


def panes(p, col, stone, glass, bar):
    """Three square panes, one over the other, 5 by 12."""
    x, y = 32 + col * 8 + 2, 74
    m = np.zeros((H, W), bool)
    m[y:y + 12, x:x + 5] = True
    surround(p, m, stone)
    p.mask(m, bar)
    for k, (j, h) in enumerate(((1, 3), (5, 3), (9, 2))):
        p.rect(x + 1, y + j, 3, h, glass[k]); p.rect(x + 1, y + j, 1, h, glass[k + 1])
    p.rect(x - 3, y + 12, 11, 2, stone[-1]); p.rect(x - 3, y + 14, 11, 1, stone[1])


# ---------------------------------------------------------------- doors
def door(p, col, jamb, lintel, horns=False, lattice=False):
    """A door of one column by two rows, under a dark lintel. horns: the ends of the lintel stand up."""
    x, y = 32 + col * 8, 112
    p.rect(x - 2, y, 2, 16, jamb[-2]); p.rect(x - 2, y, 1, 16, jamb[-1])
    p.rect(x + 8, y, 2, 16, jamb[2])
    p.rect(x, y, 8, 16, jamb[-2]); p.rect(x + 7, y, 1, 16, jamb[4])
    p.rect(x - 2, y - 3, 12, 3, lintel[2]); p.rect(x - 2, y - 3, 12, 1, lintel[5]); p.rect(x - 2, y - 1, 12, 1, lintel[0])
    if horns:
        for a in (x - 2, x + 7):
            p.rect(a, y - 5, 3, 3, lintel[3]); p.rect(a, y - 5, 3, 1, lintel[6])
    if lattice:                                             # iron bars with the dark behind them
        p.rect(x + 1, y + 1, 6, 15, (0, 0, 0))
        for i in (1, 3, 5):
            p.rect(x + i, y + 1, 1, 15, jamb[-1] if i < 5 else jamb[-3])
        for j in (3, 7, 11):
            p.rect(x + 1, y + j, 6, 1, jamb[-3])
        return
    for i, c in enumerate(((3, 1, 0), (2, 1, 0), (0, 0, 0), (2, 1, 0), (1, 0, 0), (1, 0, 0))):
        p.rect(x + 1 + i, y + 1, 1, 15, c)
    for j in (3, 11):
        p.rect(x + 1, y + j, 5, 1, IRON[3])
    p.rect(x + 5, y + 7, 1, 2, (7, 6, 1))


# ---------------------------------------------------------------- fire
def flame(p, x, y, s, c=FIRE):
    """A flame on the point x, y, s pixels high."""
    for k, col in enumerate(c):
        h = s * (1 - k * 0.22)
        for j in range(int(h)):
            t = j / h
            half = s * 0.36 * (1 - k * 0.23) * np.sin(np.pi * min(0.25 + t * 0.75, 1)) ** 0.8
            a = int(round(x - half + np.sin(t * 4) * s * 0.07))
            p.rect(a, int(y - j), max(int(round(half * 2)), 1), 1, col)


WARM = ((1, 0, -1), (1, 1, 0), (0, 0, -1))              # firelight on a pale wall
GILT = ((1, 0, 0), (1, 1, 0), (1, 1, 0))                # on a yellow one
COAL = ((1, 0, 0), (1, 0, 0), (1, 1, 0))                # on a black one


def glow(p, x, y, r, add):
    """Firelight on the wall in clear rings."""
    d = np.hypot((XX - x) / r, (YY - y) / (r * 0.85))
    for lim, a in zip((1, 0.68, 0.38), add):
        m = (d < lim) & (YY < GROUND) & (YY > 64)
        p.p[m] = np.clip(p.p[m] + np.array(a), 0, 7)


def torch(p, x, y, add=WARM, r=22):
    glow(p, x, y - 4, r, add)
    fitting(p, x, y)


def fitting(p, x, y):
    """The torch itself, without its light."""
    p.rect(x - 1, y, 3, 10, OAK[2]); p.rect(x - 1, y, 1, 10, OAK[5])
    p.rect(x - 3, y - 1, 7, 3, IRON[2]); p.rect(x - 3, y - 1, 7, 1, IRON[4])
    flame(p, x, y - 2, 12)


# ---------------------------------------------------------------- carving
def knot(p, x0, x1, y, rp, back, period=20, amp=3):
    """A band of two strands that pass over and under each other, 11 pixels high."""
    m = (XX >= x0) & (XX < x1)
    p.mask(m & (YY >= y) & (YY < y + 11), back)
    p.mask(m & (YY == y), rp[-2]); p.mask(m & (YY == y + 10), rp[1])
    t = (XX - x0) * 2 * np.pi / period
    mid = y + 5
    a, b = np.rint(mid + amp * np.sin(t)), np.rint(mid - amp * np.sin(t))
    over = np.floor(((XX - x0) + period / 4) / (period / 2)) % 2 == 0
    for first in (True, False):
        for s, hi in ((a, True), (b, False)):
            q = m & (over == (hi == first))
            p.mask(q & (np.abs(YY - s) <= 1), rp[-3]); p.mask(q & (YY == s - 1), rp[-1])


def teeth(p, y, h, w, c, d, edge):
    """A painted band of points."""
    f = np.abs((XX % w) - w // 2) * 2 * h // w
    m = (YY >= y) & (YY < y + h)
    p.mask(m, d); p.mask(m & (YY - y >= f), c)
    p.rect(0, y - 1, W, 1, edge[-1]); p.rect(0, y + h, W, 1, edge[1])


def boss(p, x, y, r, rp, back, rays=8):
    """A round carving: a wheel of the sun."""
    d, a = np.hypot(XX - x, YY - y), np.arctan2(YY - y, XX - x)
    p.mask(d < r + 1.5, rp[1]); p.mask(d < r + 0.3, rp[-2]); p.mask((d < r + 0.3) & (XX - x + YY - y > r * 0.6), rp[-4])
    p.mask(d < r - 1.7, back)
    w = np.abs((a / (2 * np.pi) * rays + 0.5) % 1 - 0.5) * 2 * np.pi / rays * d
    p.mask((d < r - 1.7) & (w < 0.9), rp[-3])
    p.mask(d < r * 0.36, rp[-2]); p.mask(d < r * 0.18, rp[2])


# ---------------------------------------------------------------- hangings
def cloth(p, x, y, w, h, main, trim, motif='', foot=0, rod=OAK):
    """A hanging in folds, with a picture. foot: 0 straight with a fringe, 1 a point, 2 two tails."""
    mid = (w - 1) / 2
    for i in range(w):
        cut = 0 if foot == 0 else abs(i - mid) * 0.7 if foot == 1 else (mid - abs(i - mid)) * 0.7
        n = int(h - cut)
        p.rect(x + i, y, 1, n, main[2 + (i * 5 // w) % 2])
        p.rect(x + i, y + n - 2, 1, 2, trim)
        if foot == 0 and i % 3 != 2:
            p.rect(x + i, y + n, 1, 3, main[1])
    p.rect(x, y, 2, h - (0 if foot != 1 else int(mid * 0.7)), trim); p.rect(x + w - 2, y, 2, h - (0 if foot != 1 else int(mid * 0.7)), trim)
    p.rect(x, y + 3, w, 1, trim)
    p.rect(x - 3, y - 2, w + 6, 3, rod[3]); p.rect(x - 3, y - 2, w + 6, 1, rod[6]); p.rect(x - 3, y, w + 6, 1, rod[1])
    cx, cy = x + w // 2, y + 6 + (h - 10) // 2 - (3 if foot else 0)
    dot = lambda dx, dy, ww, hh=1, c=trim: p.rect(cx + dx, cy + dy, ww, hh, c)
    if motif == 'tree':
        dot(-1, -4, 2, 12)
        for i in range(6):
            dot(-2 - i, 1 - i, 1, 2); dot(1 + i, 1 - i, 1, 2)
        for a, b, r in ((0, -9, 4), (-6, -5, 3), (5, -5, 3), (-9, 0, 2), (8, 0, 2)):
            for j in range(-r, r):
                h = int(np.sqrt(r * r - (j + 0.5) ** 2) + 0.5)
                dot(a - h, b + j, 2 * h)
        dot(-3, 7, 6); dot(-5, 8, 10); dot(-7, 9, 5); dot(2, 9, 5)
    elif motif == 'ship':
        for j, a in enumerate((8, 7, 6, 4)):
            dot(-a, 5 + j, 2 * a)
        dot(-9, 2, 2, 4); dot(7, 2, 2, 4); dot(-1, -9, 2, 14)
        for j in range(8):
            dot(-6, -8 + j, 12, 1, (7, 7, 6) if j % 4 < 2 else main[1])
        dot(-9, 11, 5); dot(-2, 11, 5); dot(5, 11, 4)
    elif motif == 'sun':
        for j in range(-9, 10):
            for i in range(-9, 10):
                d, a = np.hypot(i, j), np.arctan2(j, i)
                if d < 4.3 or (5.4 < d < 9.3 and abs((a / (2 * np.pi) * 8 + 0.5) % 1 - 0.5) * 0.785 * d < 1.1):
                    dot(i, j, 1)
    elif motif == 'peaks':
        for a, top, n in ((4, -3, 10), (-3, -9, 16)):
            for j in range(n):
                h = j * 7 // 12
                dot(a - h - 1, top + j, h + 1, 1, (7, 7, 7) if j < 5 else trim)
                dot(a, top + j, h + 1, 1, (5, 6, 7) if j < 4 else (5, 3, 0))
        dot(-10, 8, 20, 2)
    elif motif == 'knot':
        for q in range(-12, 13, 8):
            for j in range(-4, 5):
                a = 4 - abs(j)
                dot(-a - 1, q + j, 2); dot(a - 1, q + j, 2)
    elif motif == 'bars':
        for q in range(-12, 13, 8):
            for i in range(-(w // 2) + 4, w // 2 - 4):
                dot(i, q - abs(i) // 2, 1, 2)


def tidy(p):
    """Every pixel with no neighbour of its own colour takes the colour beside it."""
    for _ in range(4):
        c = p.p[..., 0] * 64 + p.p[..., 1] * 8 + p.p[..., 2]
        q = np.pad(c, 1, constant_values=-1)
        alone = np.ones(c.shape, bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    alone &= q[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] != c
        alone[:, 0] = False
        if not alone.any():
            break
        p.p[alone] = np.roll(p.p, 1, 1)[alone]
    return p
