"""A hall of plum stone with a floor of grey flags. Five windows, three torches."""
from fam_hellhalls import *

STONE = ramp((0, 0, 0), (1, 0, 1), (2, 1, 2), (4, 1, 1), n=7)


def draw():
    p = start(22)
    wall(p, courses(p, (6,), ((7, 13),)), STONE)
    light(p, YY < GROUND, 67, 93, 26, 21)
    light(p, YY < GROUND, 147, 93, 26, 21)
    light(p, YY < GROUND, 276, 93, 26, 21)
    trusses(p, WOOD)
    for x in (8, 299):
        pillar(p, x, 84, 13, STONE, 0)
    for c in (6, 16, 20, 24, 28):
        lancet(p, c, WOOD)
    torch(p, 67, 96, 0)
    torch(p, 147, 96, 0)
    torch(p, 276, 96, 0)
    floor(p, FLAGS, 'flags', (0, 5, 12, 21, 31), 26, wear=((99, 153, 3), (254, 153, 3), (34, 155, 4), (235, 156, 4), (64, 157, 4)))
    return end(p)
