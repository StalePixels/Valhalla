"""A hall of golden boards with a white stone floor, and a morning of rose and gold in the windows."""
from fam_halls import *


def draw():
    p = Pic(60)
    boards(p, HONEY, 13, 0.6)
    for y in (66, 102):
        p.rect(0, y, W, 4, HONEY[4]); p.rect(0, y, W, 1, HONEY[7]); p.rect(0, y + 3, W, 1, HONEY[0])
    skirting(p, OAK, 4)
    open_roof(p, OAK, EBONY)
    tie_beam(p, OAK)
    boss(p, 160, 38, 10, GOLD, OAK[1], 8)
    pillars(p, 11, 88, 15, HONEY, GOLD, (100, 114), kind=2)
    for x in (158, 266):
        torch(p, x, 86, GILT)
    cloth(p, 74, 74, 30, 40, RED, GOLD[6], 'sun', 1)
    cloth(p, 210, 74, 22, 40, RED, GOLD[6], 'knot', 1)
    for c in (2, 12, 20, 26):
        lancet(p, c, SAND, [(5, 4, 6), (7, 5, 5), (7, 6, 4)], (2, 0, 0))
    door(p, 16, CHALK, EBONY, horns=True)
    flags(p, CHALK, 160, 34, lo=0.64)
    return tidy(p)
