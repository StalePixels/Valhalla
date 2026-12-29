"""A white hall of long stones with a carved band, over a floor of golden planks."""
from fam_halls import *


def draw():
    p = Pic(77)
    ashlar(p, CHALK, 8, 28, 0.74, 0.1, seed=3, chips=26)
    knot(p, 0, W, 98, CHALK, CHALK[2], 26)
    skirting(p, CHALK, 4)
    dark_ceiling(p, OAK, EBONY, (7, 7, 6), 2, 30)
    pillars(p, 11, 82, 15, CHALK, CHALK, kind=2)
    for x in (82, 154, 228):
        torch(p, x, 82, r=20)
    for c in (2, 10, 20, 28):
        slot(p, c, CHALK, [(0, 0, 2), (0, 1, 3), (1, 3, 5)], (3, 4, 5))
    flags(p, HONEY, 160, 26, lo=0.54, planks=True)
    return tidy(p)
