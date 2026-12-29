"""A hall of pale blue marble with gilded pillars and cloth, over a golden floor."""
from fam_halls import *


def draw():
    p = Pic(79)
    ashlar(p, MARBLE, 16, 24, 0.74, 0.1, seed=12, chips=0)
    n = p.noise(26, 9, 2)
    p.mask((YY < GROUND) & (np.abs(n - 0.5) < 0.012), MARBLE[4])
    skirting(p, GOLD, 4)
    dark_ceiling(p, OAK, EBONY, (7, 7, 5), 0, 30)
    pillars(p, 11, 82, 15, MARBLE, GOLD, (98, 110))
    for x in (76, 243):
        torch(p, x, 88, r=20)
    cloth(p, 122, 74, 34, 40, BLUE, GOLD[6], 'sun', 1)
    cloth(p, 193, 74, 34, 40, BLUE, GOLD[6], 'tree', 1)
    for c in (2, 8, 18, 28):
        slot(p, c, MARBLE, [(0, 0, 2), (1, 1, 4), (3, 2, 5)], GOLD[4])
    flags(p, HONEY, 160, 32, lo=0.56)
    return tidy(p)
