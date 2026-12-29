"""A hall of long thin bricks with a floor of planks from side to side. Four windows, a pale door with iron bars."""
from fam_hellhalls import *

STONE = ramp((1, 0, 0), (2, 0, 0), (3, 1, 0), (4, 1, 1), (5, 2, 1), n=8)


def draw():
    p = start(260)
    wall(p, courses(p, (5,), ((14, 24),)), STONE)
    light(p, YY < GROUND, 110, 94, 22, 18)
    light(p, YY < GROUND, 174, 94, 22, 18)
    light(p, YY < GROUND, 244, 94, 22, 18)
    trusses(p, WOOD, carve='notch')
    for x in (8, 298):
        pillar(p, x, 84, 14, STONE, 2)
    for c in (2, 12, 20, 28):
        lancet(p, c, WOOD)
    door(p, 28, ASH, WOOD, studs=True)
    torch(p, 110, 97, 2)
    torch(p, 174, 97, 2)
    torch(p, 244, 97, 2)
    floor(p, OAK, 'across', (0, 4, 8, 13, 19, 26, 34), 60, wear=((40, 152, 3), (191, 153, 4), (182, 154, 4), (165, 155, 4), (97, 157, 3), (230, 157, 4)))
    return end(p)
