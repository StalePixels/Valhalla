"""A sandstone hall of great blocks with a painted band, over a pale floor."""
from fam_halls import *


def draw():
    p = Pic(78)
    ashlar(p, SAND, 13, 40, 0.7, 0.1, seed=9, chips=30)
    teeth(p, 100, 8, 16, (5, 2, 0), SAND[5], SAND)
    skirting(p, SAND, 4)
    dark_ceiling(p, OAK, EBONY, (7, 6, 4), 2, 22)
    pillars(p, 9, 82, 18, SAND, GOLD, (104,))
    for x in (92, 140, 266):
        torch(p, x, 86, GILT)
    cloth(p, 187, 74, 34, 42, RED, GOLD[6], 'peaks', 2)
    for c in (4, 10, 16, 26):
        slot(p, c, SAND, [(1, 0, 2), (2, 1, 3), (5, 2, 3)], (3, 2, 1))
    flags(p, CHALK, 160, 38, lo=0.64)
    return tidy(p)
