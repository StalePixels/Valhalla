"""A hall with bands of red brick between courses of violet blocks, and a floor of narrow boards. Three windows, no door."""
from fam_hellhalls import *

STONE = [(0, 0, 0), (1, 0, 0), (1, 0, 1), (2, 0, 1), (2, 1, 2), (3, 1, 2), (4, 2, 3)]
BRICK = ramp((1, 0, 0), (3, 0, 0), (4, 1, 0), (5, 2, 1), n=7)


def draw():
    p = start(267)
    wall(p, courses(p, (11, 11, 4, 4), ((14, 22), (14, 22), (8, 13), (8, 13))), STONE)
    blocks = p.p.copy()
    wall(p, courses(p, (11, 11, 4, 4), ((14, 22), (14, 22), (8, 13), (8, 13))), BRICK)
    band = (GROUND - 1 - YY) % 30 >= 22                     # two courses of brick over two of blocks
    p.p[~band] = blocks[~band]
    light(p, YY < GROUND, 116, 93, 26, 21)
    light(p, YY < GROUND, 184, 93, 26, 21)
    light(p, YY < GROUND, 268, 93, 26, 21)
    trusses(p, WOOD, straps=(42, 96, 124))
    for x in (8, 299):
        pillar(p, x, 84, 13, STONE, 1)
    for c in (6, 16, 22):
        lancet(p, c, WOOD)
    torch(p, 116, 96, 0)
    torch(p, 184, 96, 0)
    torch(p, 268, 96, 0)
    floor(p, OAK, 'boards', (0, 6, 13, 21, 32), 11, wear=((83, 154, 4), (180, 154, 3), (40, 156, 4), (276, 156, 4), (143, 157, 4), (112, 158, 5)))
    return end(p)
