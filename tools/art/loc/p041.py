"""A hall of upright black stones with a floor of large flags. Five windows, a yellow door with iron bars."""
from fam_hellhalls import *

STONE = ramp((0, 0, 0), (1, 0, 1), (2, 1, 1), (3, 1, 2), (4, 2, 2), n=8)


def draw():
    p = start(288)
    wall(p, pillars_of_stone(p, 7, 11), STONE, hot=ramp((1, 0, 0), (3, 0, 0), (5, 1, 0), n=7), hot_share=0.12)
    light(p, YY < GROUND, 112, 93, 26, 21)
    light(p, YY < GROUND, 176, 93, 26, 21)
    light(p, YY < GROUND, 238, 93, 26, 21)
    trusses(p, WOOD, carve='studs', straps=(72, 119))
    for x in (8, 297):
        pillar(p, x, 84, 15, STONE, 2)
    for c in (4, 12, 16, 20, 28):
        lancet(p, c, WOOD)
    door(p, 28, OAK, WOOD, studs=True)
    torch(p, 112, 96, 0)
    torch(p, 176, 96, 0)
    torch(p, 238, 96, 0)
    floor(p, FLAGS, 'flags', (0, 7, 16, 27), 38, wear=((37, 154, 4), (262, 154, 4), (227, 155, 3), (101, 158, 4)))
    return end(p)
