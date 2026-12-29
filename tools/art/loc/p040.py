"""A hall of brown and red field stones with a floor of wide planks. Three windows, a yellow door with iron bars."""
from fam_hellhalls import *

STONE = ramp((1, 0, 0), (2, 0, 0), (3, 1, 1), (4, 2, 1), n=7)


def draw():
    p = start(281)
    wall(p, rubble(p, 19, 12), STONE, hot=ramp((2, 0, 0), (4, 0, 0), (5, 1, 0), n=7), hot_share=0.14)
    light(p, YY < GROUND, 64, 95, 30, 24)
    light(p, YY < GROUND, 180, 95, 30, 24)
    light(p, YY < GROUND, 256, 95, 30, 24)
    trusses(p, WOOD, carve='groove')
    for x in (8, 296):
        pillar(p, x, 82, 16, STONE, 0)
    for c in (6, 14, 22):
        lancet(p, c, WOOD)
    door(p, 14, OAK, WOOD, studs=True)
    torch(p, 64, 98, 1)
    torch(p, 180, 98, 1)
    torch(p, 256, 98, 1)
    floor(p, OAK, 'across', (0, 5, 11, 18, 27), 84, wear=((95, 153, 7), (266, 153, 4), (65, 155, 4), (166, 156, 4), (198, 158, 3)))
    return end(p)
