"""A hall of white cut stone over a golden floor, hung with blue and green cloth."""
from fam_halls import *


def draw():
    p = Pic(62)
    ashlar(p, CHALK, 10, 30, 0.72, 0.1, seed=5, chips=16)
    skirting(p, CHALK, 4)
    open_roof(p, HONEY, OAK)
    tie_beam(p, HONEY)
    boss(p, 142, 40, 7, CHALK, CHALK[2], 4); boss(p, 160, 38, 10, CHALK, CHALK[2], 8); boss(p, 178, 40, 7, CHALK, CHALK[2], 4)
    pillars(p, 11, 88, 15, CHALK, HONEY, (106,))
    for x in (126, 233):
        torch(p, x, 90)
    cloth(p, 84, 72, 28, 42, BLUE, GOLD[6], 'ship')
    cloth(p, 170, 72, 28, 42, GREEN, GOLD[6], 'tree')
    cloth(p, 254, 72, 28, 42, BLUE, GOLD[6], 'peaks')
    for c in (4, 14, 22):
        lancet(p, c, CHALK, [(1, 3, 6), (3, 5, 7), (7, 6, 4)], (1, 0, 1))
    door(p, 12, HONEY, EBONY, horns=True)
    flags(p, HONEY, 190, 30, lo=0.54)
    return tidy(p)
