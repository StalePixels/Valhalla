"""A black hall with red light in its narrow windows, over a floor of old gold."""
from fam_halls import *


def draw():
    p = Pic(65)
    ashlar(p, SOOT, 11, 34, 0.42, seed=7, chips=0)
    skirting(p, SOOT)
    dark_ceiling(p, CHAR, EBONY, (6, 5, 4), 0, 26)
    pillars(p, 11, 82, 15, CHAR, SOOT, (98, 110))
    for x in (92, 230):
        torch(p, x, 88, COAL)
    cloth(p, 138, 76, 26, 38, RED, (6, 3, 0), 'bars', 2, CHAR)
    cloth(p, 244, 76, 26, 38, RED, (6, 3, 0), 'bars', 2, CHAR)
    for c in (2, 10, 18, 22):
        slot(p, c, CHAR, EMBER, (1, 0, 0))
    flags(p, HONEY, 160, 36, lo=0.42)
    return tidy(p)
