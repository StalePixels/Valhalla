"""A vault of black slabs with red joints, and a floor of boards. Five windows, a door under a horned lintel."""
from fam_hellhalls import *

STONE = [(0, 0, 0), (0, 0, 0), (1, 0, 1), (1, 1, 1), (2, 1, 1), (2, 1, 2), (4, 2, 3)]
RED = ramp((1, 0, 0), (2, 0, 0), (4, 0, 0), (5, 1, 0), (7, 3, 1), n=8)


def draw():
    p = start(211)
    wall(p, courses(p, (12, 5), ((22, 34), (10, 18))), STONE, mortar=(3, 0, 0))
    light(p, YY < GROUND, 76, 94, 22, 18)
    light(p, YY < GROUND, 184, 94, 22, 18)
    light(p, YY < GROUND, 262, 94, 22, 18)
    vault(p, RED, courses(p, (12, 5), ((16, 24), (8, 14))), ((7, 3, 1), (4, 1, 0)), ribs=6, groove=(1, 0, 0))
    for x in (8, 297):
        pillar(p, x, 94, 15, STONE, 1)
    for c in (2, 10, 16, 24, 28):
        lights3(p, c, RED)
    door(p, 14, OAK, WOOD, horns=True)
    torch(p, 76, 97, 2)
    torch(p, 184, 97, 2)
    torch(p, 262, 97, 2)
    floor(p, OAK, 'boards', (0, 7, 15, 23, 33), 20, wear=((56, 152, 3), (82, 152, 4), (41, 155, 3), (105, 158, 3), (225, 158, 3)))
    return end(p)
