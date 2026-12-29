"""The canvas, the materials and simple things to draw with. A colour is (red, green, blue), each 0 to 7, as the Next has them."""
import numpy as np

W, H = 320, 168
X0, Y0 = 32, 32                 # column 0 and row 0 of the game in the picture


def ramp(*stops, n):
    """n colours through the stops, dark to light."""
    s = np.array(stops, float)
    t = np.linspace(0, len(s) - 1, n)
    i = np.minimum(t.astype(int), len(s) - 2)
    f = (t - i)[:, None]
    return np.rint(s[i] * (1 - f) + s[i + 1] * f).astype(int)


class Pic:
    def __init__(self, seed):
        self.p = np.zeros((H, W, 3), int)
        self.r = np.random.RandomState(seed)

    def put(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.p[int(y), int(x)] = c

    def rect(self, x, y, w, h, c):
        self.p[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0)] = c

    def mask(self, m, c):
        self.p[m] = c

    def tones(self, m, v, rp):
        """Colours the pixels of mask m with ramp rp by v, 0 to 1."""
        i = np.clip((v * len(rp)).astype(int), 0, len(rp) - 1)
        self.p[m] = np.asarray(rp)[i][m]

    def noise(self, sx, sy, octaves=3, w=W, h=H):
        """Smooth noise, 0 to 1, with cells of sx by sy pixels."""
        out, amp, tot = np.zeros((h, w)), 1.0, 0.0
        for _ in range(octaves):
            gw, gh = int(w / sx) + 3, int(h / sy) + 3
            g = self.r.rand(gh, gw)
            x, y = np.arange(w) / sx, np.arange(h) / sy
            xi, yi = x.astype(int), y.astype(int)
            fx, fy = x - xi, y - yi
            fx, fy = fx * fx * (3 - 2 * fx), (fy * fy * (3 - 2 * fy))[:, None]
            a = g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx
            b = g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx
            out += amp * (a * (1 - fy) + b * fy)
            tot += amp
            amp *= 0.5
            sx, sy = max(sx / 2, 1), max(sy / 2, 1)
        out /= tot
        return np.clip((out - 0.5) * 1.5 + 0.5, 0, 0.999)

    def ridge(self, base, amp, step, rough=0.55):
        """A line of hills: y for each x."""
        n = 1
        while n * step < W + step:
            n *= 2
        pts = np.zeros(n + 1)
        pts[0], pts[n] = self.r.uniform(-1, 1, 2) * 0.4
        d, a = n, 1.0
        while d > 1:
            for i in range(d // 2, n, d):
                pts[i] = (pts[i - d // 2] + pts[i + d // 2]) / 2 + self.r.uniform(-a, a)
            d //= 2
            a *= rough
        y = np.interp(np.arange(W), np.arange(n + 1) * step, pts)
        return base - amp * (y - y.min()) / max(y.max() - y.min(), 0.01)


YY, XX = np.mgrid[0:H, 0:W]


# ---------------------------------------------------------------- the sky
SKIES = {
    'hell': ramp((0, 0, 0), (2, 0, 1), (4, 1, 1), (6, 2, 0), n=11),
    'midgard': ramp((1, 2, 5), (2, 4, 6), (4, 6, 7), (6, 7, 7), n=10),
    'asgard': ramp((1, 2, 5), (3, 3, 6), (6, 5, 5), (7, 6, 4), n=11),
}
CLOUDS = {
    'hell': [(2, 0, 0), (3, 1, 1), (4, 1, 0)],
    'midgard': [(5, 6, 7), (6, 7, 7), (7, 7, 7)],
    'asgard': [(6, 4, 5), (7, 6, 5), (7, 7, 6)],
}


def sky(p, realm, horizon):
    v = YY / horizon + (p.noise(90, 6, 2) - 0.5) * 0.12
    m = YY < horizon + 24
    p.tones(m, np.clip(v, 0, 0.999), SKIES[realm])
    if realm == 'hell':
        for _ in range(26):
            p.put(p.r.randint(W), p.r.randint(4, horizon // 2), (5, 3, 1))
    for _ in range(p.r.randint(3, 6)):
        cloud(p, p.r.randint(-20, W), p.r.randint(6, max(horizon - 34, 12)), p.r.randint(30, 80), CLOUDS[realm])


def cloud(p, x, y, w, c):
    top = np.full(W, 999.0)
    for _ in range(5 + w // 12):
        cx, r = x + p.r.randint(w), p.r.randint(3, 4 + w // 9)
        e = 1 - ((np.arange(W) - cx) / (r * 1.6)) ** 2
        t = y - r * np.sqrt(np.clip(e, 0, None))
        top = np.where(e > 0, np.minimum(top, t), top)
    low = y + 1 + (np.arange(W) // 5 + x) % 2
    m = (YY >= top) & (YY <= low)
    d = YY - top
    p.mask(m, c[0])
    p.mask(m & (d < 5), c[1])
    p.mask(m & (d < 2), c[2])


# ---------------------------------------------------------------- hills and mountains
def range_(p, base, amp, rp, step=5, snow=None, rough=0.55, foot=None):
    """A range of rock with the light from the left."""
    y = p.ridge(base, amp, step, rough)
    n = p.noise(16, 22, 4)
    slope = np.gradient(np.convolve(np.pad(y, 4, 'edge'), np.ones(5) / 5, 'same')[4:-4])
    relief = np.roll(n, -2, 1) - np.roll(n, 2, 1)
    v = 0.5 - relief * 2.6 + np.clip(-slope, -0.7, 0.7)[None, :] * np.clip(1.2 - (YY - y) / 30, 0, 1) * 0.45
    m = YY >= y
    if foot:
        m &= YY < foot
    p.tones(m, np.clip(v, 0, 0.999), rp)
    if snow is not None:
        d = YY - y
        s = m & (d < snow * (0.35 + 1.3 * n)) & (v > 0.18)
        p.mask(s, (5, 6, 7))
        p.mask(s & (v > 0.45), (7, 7, 7))
    return y


ROCK = {
    'hell': (ramp((1, 0, 1), (2, 0, 1), (3, 1, 1), n=5), ramp((0, 0, 0), (1, 0, 0), (3, 1, 0), n=6)),
    'midgard': (ramp((2, 3, 5), (3, 4, 6), (5, 6, 7), n=5), ramp((1, 1, 2), (2, 3, 3), (4, 5, 5), n=7)),
    'asgard': (ramp((3, 3, 5), (4, 4, 6), (6, 5, 6), n=5), ramp((1, 1, 3), (3, 3, 4), (6, 5, 4), n=7)),
}
LEAF = {
    'hell': ramp((0, 1, 0), (1, 1, 0), (2, 3, 0), (4, 4, 1), n=7),
    'midgard': ramp((0, 1, 1), (0, 2, 1), (1, 4, 1), (3, 6, 2), n=8),
    'asgard': ramp((0, 2, 1), (1, 3, 1), (3, 5, 1), (6, 7, 2), n=8),
}
ICE = {
    'hell': ramp((1, 1, 3), (3, 3, 4), (5, 4, 5), (7, 6, 6), n=8),
    'midgard': ramp((2, 4, 6), (4, 6, 7), (7, 7, 7), n=7),
    'asgard': ramp((3, 4, 6), (5, 6, 7), (7, 7, 7), n=7),
}
WATER = {
    'hell': ramp((0, 0, 1), (1, 0, 2), (3, 1, 2), (6, 3, 1), n=7),
    'midgard': ramp((0, 1, 3), (0, 2, 5), (1, 4, 6), (5, 7, 7), n=8),
    'asgard': ramp((0, 1, 4), (1, 3, 6), (3, 5, 7), (7, 7, 5), n=8),
}
EARTH = {
    'hell': ramp((1, 0, 0), (2, 1, 0), (4, 2, 1), (5, 3, 1), n=7),
    'midgard': ramp((2, 1, 0), (3, 2, 1), (5, 4, 2), (6, 5, 3), n=7),
    'asgard': ramp((3, 2, 0), (5, 4, 1), (6, 5, 2), (7, 6, 4), n=7),
}


def tuft(p, x, y, h, rp, lean=0):
    for b in range(-1, 2):
        for k in range(max(h - abs(b), 1)):
            p.put(x + b + (b * k) // 3 + lean * k // 4, y - k, rp[min(len(rp) - 1, 2 + k)])


def land(p, m, rp, sx, sy, lo=0.15, hi=0.85, near=True):
    """Ground: long flat patches, lighter to the front."""
    n = p.noise(sx, sy, 3)
    p.tones(m, np.clip(lo + (hi - lo) * n, 0, 0.999), rp)


def grass(p, y0, y1, rp, count, size=(2, 5), flowers=()):
    for _ in range(count):
        y = p.r.randint(y0, y1)
        x = p.r.randint(W)
        tuft(p, x, y, p.r.randint(*size), rp, p.r.randint(-1, 2))
        if len(flowers) and p.r.rand() < 0.16:
            p.put(x, y - 4, flowers[p.r.randint(len(flowers))])
            p.put(x + 1, y - 4, flowers[p.r.randint(len(flowers))])


def pine(p, x, y, h, rp):
    w = max(h // 3, 2)
    p.rect(x, y - 2, 1 + h // 24, 3, (2, 1, 0))
    for k in range(h):
        t = k / h
        half = int(w * t * (0.55 + 0.45 * ((k % max(h // 5, 3)) / max(h // 5 - 1, 2)))) + (k > 1)
        for q in range(-half, half + 1):
            v = 0.62 - 0.5 * (q + half * 0.3) / max(half, 1) - 0.25 * ((k % max(h // 5, 3)) == 0)
            v += 0.12 * ((x * 7 + q * 5 + k * 3) % 3 - 1)
            p.put(x + q, y - h + k, rp[int(np.clip(v, 0, 0.99) * len(rp))])


def oak(p, x, y, r, rp, bark):
    th = r + r // 2
    for k in range(th):
        for q in range(-1, 2):
            p.put(x + q, y - k, bark[4 - (q + 1) * 2])
    for _ in range(9):
        cx, cy, rr = x + p.r.randint(-r, r + 1), y - th - p.r.randint(0, r), max(int(r * p.r.uniform(0.45, 0.75)), 2)
        for v in range(-rr, rr + 1):
            for u in range(-rr, rr + 1):
                if u * u + v * v <= rr * rr:
                    s = 0.5 - 0.36 * (u + v * 1.4) / rr + 0.14 * ((u * 3 + v * 7) % 3 - 1)
                    p.put(cx + u, cy + v, rp[int(np.clip(s, 0, 0.99) * len(rp))])


def water(p, m, rp, y0, y1):
    v = 0.25 + 0.35 * (1 - (YY - y0) / max(y1 - y0, 1)) + (p.noise(34, 3, 3) - 0.5) * 0.7
    p.tones(m, np.clip(v, 0, 0.8), rp)
    for _ in range(170):
        y = y0 + int((y1 - y0) * p.r.rand() ** 1.5)
        x, n = p.r.randint(W), 2 + (y - y0) // 6 + p.r.randint(4)
        c = rp[-1] if p.r.rand() < 0.3 else rp[-3]
        for k in range(n):
            if 0 <= x + k < W and 0 <= y < H and m[y, x + k]:
                p.put(x + k, y, c)
