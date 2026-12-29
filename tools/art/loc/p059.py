"""A white plastered hall in a timber frame, with cold daylight in the pointed windows."""
from fam_halls import *


def draw():
    p = Pic(59)
    p.rect(0, 0, W, GROUND, PLASTER[6])
    n = p.noise(60, 16, 2)
    p.mask((YY < GROUND) & (n < 0.3), PLASTER[7])
    for x in (100, 160, 221):
        torch(p, x, 80, r=19)
    for x0, x1 in ((60, 40), (134, 114), (138, 158), (180, 160), (184, 204), (258, 278)):
        beam(p, x0 + 1, 122, x1 + 1, 102, 4, OAK)
    for x in (58, 134, 180, 258):
        beam(p, x, 56, x, GROUND, 6, OAK)
        for y in (62, 112):
            p.rect(x + 2, y, 2, 2, OAK[1])
    knot(p, 0, W, 95, OAK, OAK[1], 22)
    skirting(p, OAK)
    open_roof(p, OAK, EBONY)
    tie_beam(p, OAK)
    boss(p, 160, 38, 9, OAK, PLASTER[3], 6)
    pillars(p, 10, 88, 16, OAK, OAK, kind=1)
    for x in (100, 160, 221):
        fitting(p, x, 80)
    for c in (6, 10, 20, 26):
        lancet(p, c, OAK, [(3, 5, 7), (4, 6, 7), (6, 7, 7)], (1, 1, 2))
    flags(p, HONEY, 160, 24, lo=0.5, planks=True)
    return tidy(p)
