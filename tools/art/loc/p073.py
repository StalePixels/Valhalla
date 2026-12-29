"""A hall of golden boards hung with red cloth, over a pale stone floor."""
from fam_halls import *


def draw():
    p = Pic(73)
    boards(p, SAND, 16, 0.68)
    knot(p, 0, W, 111, SAND, OAK[2], 24)
    skirting(p, OAK, 4)
    dark_ceiling(p, OAK, EBONY, (7, 6, 4), 0, 32)
    pillars(p, 10, 82, 16, SAND, OAK, (100,), kind=1)
    for x in (62, 186, 264):
        torch(p, x, 86, GILT)
    cloth(p, 106, 74, 32, 34, RED, (7, 6, 2), 'ship')
    for c in (6, 16, 22, 26):
        slot(p, c, SAND, NIGHT, (3, 2, 1))
    flags(p, CHALK, 160, 24, lo=0.64)
    return tidy(p)
