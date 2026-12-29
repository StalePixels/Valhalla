"""A burnt hall: black stone, charred rafters, and a red sky where the roof is gone at the two corners."""
from fam_halls import *


def red_sky(p, m):
    n = p.noise(44, 7, 2)
    p.tones(m, np.clip(0.2 + YY / 110 + 0.5 * (n - 0.5), 0, 0.99), ramp((2, 0, 0), (4, 0, 0), (6, 1, 0), (7, 3, 0), n=6))
    c = XL + 2 * YY
    p.mask(m & (c >= 108) & (c < 114) & (XL > 22), CHAR[1])
    p.mask(m & (c >= 92) & (c < 97) & (XL < 50), CHAR[1])


def draw():
    p = Pic(57)
    ashlar(p, SOOT, 9, 26, 0.45, seed=3, chips=0)
    for x, y in ((106, 98), (180, 112), (246, 104), (60, 110), (282, 92), (148, 68), (206, 66)):
        for i, (dx, n) in enumerate(((0, 4), (3, 3), (5, 5), (9, 2))):
            p.rect(x + dx, y + i, n, 1, CHAR[4]); p.rect(x + dx, y + i + 1, n, 1, SOOT[0])
    skirting(p, SOOT)
    open_roof(p, CHAR, EBONY, red_sky)
    tie_beam(p, CHAR)
    pillars(p, 12, 88, 14, SOOT, CHAR, (106,))
    for x in (132, 254):
        torch(p, x, 90, COAL)
    for c in (4, 8, 16, 20, 24):
        lancet(p, c, CHAR, EMBER, (1, 0, 0))
    flags(p, HONEY, 160, 22, lo=0.4, planks=True)
    for x, y, n in ((60, 158, 12), (118, 161, 9), (214, 157, 11), (262, 162, 8), (20, 156, 9)):
        p.rect(x, y, n, 2, HONEY[2]); p.rect(x + 3, y + 2, n - 5, 1, HONEY[2])
    return tidy(p)
