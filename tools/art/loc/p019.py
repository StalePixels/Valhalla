"""A vault of violet stone with a floor of grey flags. Four windows, two pale doors."""
from fam_hellhalls import *

STONE = ramp((0, 0, 0), (1, 0, 1), (2, 1, 2), (3, 1, 2), (4, 2, 2), n=7)
RED = ramp((1, 0, 0), (2, 0, 0), (4, 0, 0), (5, 1, 0), (7, 3, 1), n=8)


def draw():
    p = start(134)
    wall(p, courses(p, (7,), ((10, 18),)), STONE)
    light(p, YY < GROUND, 112, 94, 26, 21)
    light(p, YY < GROUND, 184, 94, 26, 21)
    vault(p, RED, courses(p, (8,), ((12, 18),)), ((7, 3, 1), (4, 1, 0)), ribs=9, groove=(1, 0, 0))
    for x in (8, 298):
        pillar(p, x, 94, 14, STONE, 0)
    for c in (6, 12, 22, 26):
        lights3(p, c, RED)
    door(p, 14, ASH, WOOD)
    door(p, 28, ASH, WOOD, horns=True)
    torch(p, 112, 97, 0)
    torch(p, 184, 97, 0)
    floor(p, FLAGS, 'flags', (0, 6, 13, 22, 32), 30)
    return end(p)
