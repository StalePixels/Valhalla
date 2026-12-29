"""A hall of black rubble with red fire in its joints, and a floor of small flags. Four windows, a plank door."""
from fam_hellhalls import *

STONE = [(0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 1), (1, 1, 1), (2, 1, 1), (3, 2, 2)]


def draw():
    p = start(225)
    wall(p, rubble(p, 13, 9), STONE, mortar=(3, 0, 0))
    light(p, YY < GROUND, 76, 95, 30, 24)
    light(p, YY < GROUND, 196, 95, 30, 24)
    light(p, YY < GROUND, 262, 95, 30, 24)
    trusses(p, WOOD, straps=(70, 118), carve='groove')
    for x in (8, 298):
        pillar(p, x, 84, 14, STONE, 3)
    for c in (2, 8, 16, 26):
        lancet(p, c, WOOD)
    door(p, 14, OAK, WOOD)
    torch(p, 76, 98, 1)
    torch(p, 196, 98, 1)
    torch(p, 262, 98, 1)
    floor(p, FLAGS, 'flags', (0, 4, 9, 15, 22, 30), 19, wear=((138, 152, 4), (224, 155, 4), (83, 157, 4), (142, 157, 3)))
    return end(p)
