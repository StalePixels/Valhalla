"""A black hall of rough stone with a barred door, over a floor of pale flags."""
from fam_halls import *


def draw():
    p = Pic(66)
    rubble(p, SOOT, 18, 11, 0.5, 0.05)
    skirting(p, SOOT)
    dark_ceiling(p, CHAR, EBONY, (6, 5, 5), 1)
    pillars(p, 12, 82, 14, SOOT, CHAR, (102,), kind=2)
    for x in (108, 228):
        torch(p, x, 88, COAL)
    for c in (6, 12, 16, 20, 28):
        slot(p, c, CHAR, EMBER, (1, 0, 0))
    door(p, 12, ASH, CHAR, lattice=True)
    flags(p, ASH, 130, 28, lo=0.72)
    return tidy(p)
