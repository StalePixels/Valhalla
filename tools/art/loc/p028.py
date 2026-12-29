"""A vault of rust red stone with a floor of broad flags. Four windows, a pale door."""
from fam_hellhalls import *

STONE = ramp((0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 1, 1), (5, 1, 1), n=7)
RED = ramp((1, 0, 0), (2, 0, 0), (4, 0, 0), (5, 1, 0), (7, 3, 1), n=8)


def draw():
    p = start(197)
    wall(p, rubble(p, 15, 9), STONE)
    light(p, YY < GROUND, 76, 95, 30, 24)
    light(p, YY < GROUND, 192, 95, 30, 24)
    light(p, YY < GROUND, 256, 95, 30, 24)
    vault(p, RED, rubble(p, 14, 10), ((7, 3, 1), (4, 1, 0)), ribs=14, groove=(1, 0, 0))
    for x in (8, 296):
        pillar(p, x, 94, 16, STONE, 3)
    for c in (2, 10, 16, 22):
        lights3(p, c, RED)
    door(p, 14, ASH, WOOD)
    torch(p, 76, 98, 1)
    torch(p, 192, 98, 1)
    torch(p, 256, 98, 1)
    floor(p, FLAGS, 'flags', (0, 5, 11, 18, 28), 44)
    return end(p)
