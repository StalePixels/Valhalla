"""A burnt castle with pointed windows and a pale door on grey ice."""
import fam_ice as f

PEAKS = [(0, 60), (18, 54), (32, 55), (37, 54), (47, 60), (51, 56), (62, 54), (67, 56), (78, 53), (95, 55), (120, 51), (138, 57), (143, 61), (154, 55), (160, 58), (200, 63), (232, 67), (256, 62), (270, 62), (276, 59), (287, 60), (305, 55), (319, 58)]
HILLS = [(0, 69), (20, 70), (32, 67), (41, 64), (49, 60), (53, 60), (58, 63), (64, 63), (69, 60), (73, 60), (78, 63), (110, 58), (140, 61), (156, 67), (200, 69), (232, 67), (236, 65), (249, 65), (256, 62), (269, 62), (277, 65), (287, 62), (302, 66), (319, 63)]
SWELL = [(0, 82), (34, 83), (57, 84), (73, 81), (85, 83), (232, 85), (284, 86), (319, 83)]
CREST = [(0, 119), (35, 116), (48, 119), (61, 116), (70, 117), (234, 119), (241, 117), (264, 120), (276, 118), (281, 120), (287, 118), (319, 116)]


def scorch(tower, w):
    """Burnt stones stand at the left of the towers and at the right of the low wall."""
    return (lambda i, j: 0.45 if i < w else 0.04) if tower else (lambda i, j: 0.4 if i > w else 0.03)


def draw():
    p, ice, st = f.Pic(21), f.ICE['steel'], f.b.STONE[2]
    f.sky(p, 'dusk', 76, 12)
    f.streak(p, -30, 26, 96, 7)
    f.streak(p, 20, 38, 60, 5)
    f.puff(p, 22, [(214, 6), (232, 11), (250, 7)])
    f.streak(p, 206, 34, 120, 6)
    f.streak(p, 84, 14, 110, 5)
    f.rock(p, f.line(PEAKS), f.FAR['violet'], (12, 18))
    f.rock(p, f.line(HILLS), f.NEAR['slate'], (10, 26), rim=(3, 1, 2))
    f.ice(p, ice, 80, f.line(SWELL), f.line(CREST), (90, 5), 0.05)
    f.marks(p, ice,
            [(34, 86, 23), (244, 88, 26), (267, 95, 19), (259, 100, 22), (43, 115, 16), (4, 104, 26), (296, 109, 22), (12, 148, 50), (104, 141, 44), (196, 156, 58), (268, 140, 36)],
            [(272, 83, 10), (232, 105, 19), (66, 97, 20), (76, 124, 11), (259, 124, 8), (232, 109, 8), (10, 92, 18), (60, 157, 22)])
    f.shade(p, ice, 88, 232, 34)
    left, low, right = scorch(1, 9), scorch(0, 22), scorch(1, 16)
    f.tower(p, (6, 12, 6, 4), st, low)
    f.tower(p, (4, 7, 8, 5), st, left)
    f.tower(p, (4, 16, 8, 9), st, right)
    f.battle(p, (2, 6, 3, 1), st, left)
    f.battle(p, (3, 16, 4, 0), st, right)
    for c in (8, 10, 18, 20, 22):
        f.window(p, c, 5, 'gothic', st)
    f.window(p, 17, 10, 'low gothic', st)
    f.gate(p, 13, 1, st)
    f.foot(p, ice, 88, 232, (132, 156))
    return f.done(p)
