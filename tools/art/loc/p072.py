"""A hall of whitewashed rubble with two doors, over a golden floor."""
from fam_halls import *


def draw():
    p = Pic(72)
    rubble(p, PLASTER, 20, 11, 0.76, 0.5)
    skirting(p, CHALK)
    dark_ceiling(p, OAK, EBONY, (7, 6, 5), 1)
    pillars(p, 11, 82, 15, OAK, OAK, kind=1)
    for x in (184, 262):
        torch(p, x, 88)
    cloth(p, 80, 74, 34, 36, GREEN, GOLD[6], 'tree')
    for c in (2, 12, 22, 26):
        slot(p, c, CHALK, NIGHT, (3, 4, 5))
    door(p, 4, HONEY, EBONY)
    door(p, 16, HONEY, EBONY, horns=True)
    flags(p, HONEY, 196, 28, lo=0.54)
    return tidy(p)
