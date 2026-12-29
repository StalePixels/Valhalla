"""Ecstasy: a vault of polished red and black stone with a gilded rim, warm light and a floor of honey wood. Six windows."""
from fam_hellhalls import *

STONE = ramp((1, 0, 0), (2, 0, 0), (4, 0, 0), (5, 1, 0), n=7)
RED = ramp((1, 0, 0), (2, 0, 0), (4, 0, 0), (5, 1, 0), (7, 3, 1), n=8)
BLACK = np.array([(0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1), (2, 1, 1), (4, 2, 2)])
HONEY = ramp((2, 1, 0), (4, 2, 0), (6, 4, 1), (7, 5, 2), n=8)
GILT = ramp((1, 0, 0), (4, 1, 0), (6, 3, 0), (7, 6, 2), n=8)


def draw():
    p = start(568)
    stones = courses(p, (14, 6), ((26, 26), (13, 13)))
    wall(p, stones, STONE, spread=0.1)
    red = p.p.copy()
    wall(p, stones, BLACK, spread=0.1)
    band = (GROUND - 1 - YY) % 20 >= 14                     # a course of black stone over each course of red
    p.p[~band] = red[~band]
    light(p, YY < GROUND, 84, 93, 22, 18)
    light(p, YY < GROUND, 148, 93, 22, 18)
    light(p, YY < GROUND, 208, 93, 22, 18)
    light(p, YY < GROUND, 276, 93, 22, 18)
    vault(p, RED, courses(p, (9,), ((14, 20),)), ((7, 6, 2), (6, 3, 0)), ribs=10, groove=(1, 0, 0))
    for x in (8, 296):
        pillar(p, x, 94, 16, GILT, 2)
    for c in (4, 8, 12, 16, 24, 28):
        lights3(p, c, RED)
    torch(p, 84, 96, 2)
    torch(p, 148, 96, 2)
    torch(p, 208, 96, 2)
    torch(p, 276, 96, 2)
    floor(p, HONEY, 'across', (0, 4, 9, 15, 22, 31), 48, wear=((93, 152, 3), (197, 152, 4), (275, 156, 4), (52, 157, 4), (186, 157, 4)))
    return end(p)
