"""A hall of large dark red blocks with a floor of boards. Four windows, two bowls of fire."""
from fam_hellhalls import *

STONE = ramp((0, 0, 0), (1, 0, 0), (2, 1, 1), (3, 1, 1), (4, 2, 1), n=8)


def draw():
    p = start(29)
    wall(p, courses(p, (10, 8), ((16, 26), (12, 20))), STONE)
    light(p, YY < GROUND, 140, 95, 30, 24)
    light(p, YY < GROUND, 220, 95, 30, 24)
    trusses(p, WOOD, carve='studs')
    for x in (8, 297):
        pillar(p, x, 82, 15, STONE, 1)
    for c in (2, 10, 20, 26):
        lancet(p, c, WOOD)
    torch(p, 140, 98, 1)
    torch(p, 220, 98, 1)
    floor(p, OAK, 'boards', (0, 7, 14, 22, 31), 17, wear=((74, 152, 4), (107, 152, 4), (188, 153, 6), (226, 153, 3), (199, 157, 4)))
    return end(p)
