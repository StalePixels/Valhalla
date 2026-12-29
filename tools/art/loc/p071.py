"""Valheim: the great castle of pale stone on the shore, in the gold and rose of the morning."""
from fam_lakes import *
from places import PLACES

SNOWY = [(-32, 14), (-20, 8), (-8, 20), (8, 30), (24, 21), (28, 24), (40, 18), (57, 18), (62, 22), (69, 26), (82, 20), (90, 20), (96, 25), (103, 22), (110, 20), (118, 17),
         (127, 14), (132, 18), (148, 10), (155, 10), (165, 17), (176, 22), (190, 21), (200, 23), (212, 20), (218, 24), (228, 17), (240, 23), (246, 22), (255, 14), (268, 6), (278, 13), (287, 11)]
CRAGS = [(-32, 27), (-18, 24), (0, 35), (30, 31), (50, 29), (60, 31), (78, 37), (100, 39), (140, 39), (153, 36), (166, 30), (180, 27), (210, 30), (232, 29), (244, 24), (255, 25), (270, 31), (287, 28)]
SHORE = [(-32, 82), (-20, 80), (-8, 85), (0, 89), (8, 90), (100, 90), (248, 92), (251, 94), (256, 90), (268, 84), (278, 86), (287, 82)]


def draw():
    p, d = Pic(718), PLACES[71]
    sky(p, SKIES['asgard'], Y0 + 38)
    pink = [(5, 3, 5), (6, 4, 5), (7, 5, 5), (7, 6, 5), (7, 7, 6)]
    cloud(p, 30, [(14, 26, 7), (32, 34, 11), (52, 24, 7)], pink)
    cloud(p, 22, [(222, 26, 7), (240, 34, 12), (262, 40, 10), (284, 22, 6)], pink)
    cloud(p, 32, [(232, 20, 5), (250, 26, 7)], pink)
    cloud(p, 12, [(112, 22, 4), (128, 26, 6), (146, 18, 4)], pink)
    streak(p, 41, 84, 150, pink)
    streak(p, 38, 262, 318, pink)
    far, near = ROCK_FAR, ROCK_NEAR
    range_(p, rough(p, line(SNOWY), 0.8), far, snow=17)
    low = rough(p, line(CRAGS))
    range_(p, low, near, snow=3, lean=0.8)
    y = line(SHORE)
    lake(p, WATER['asgard'], Y0 + 94, FAR - low, weed=(1, 4, 5))
    rp = LEAF['asgard']
    y = shore(p, y, (7, 7, 7), EARTH['asgard'])
    meadow(p, y, rp)
    turf(p, y, rp, 130)
    st = b.STONE[56]
    for t in d['castle']:
        tower(p, t, 56)
        if t[1] == 6:
            cast(p, X0 + 48, Y0 + 48, FOOT, 7, st)
    for t in d['battle']:
        b.battle(p, t, 56)
    for c in d['win']:
        tall_window(p, c)
    for c in (3, 11, 15):
        window(p, c * 8 + 2, 80, 4, 7, 'lancet', 56)
    for c in (21, 27, 29):
        window(p, c * 8 + 1, 81, 6, 7, 'round', 56)
    for c, k in d['gate']:
        gate(p, c, k)
    pole(p, 112, 10, 24)
    pole(p, 192, 10, 24)
    shade(p, 8, 248, rp)
    flowers(p, [(-20, 104), (20, 110), (70, 126), (128, 104), (150, 128), (214, 108), (244, 126), (272, 100)], [(7, 7, 7), (7, 5, 1), (7, 6, 2)])
    front(p, rp)
    return finish(p)


ROCK_FAR = ramp((3, 3, 5), (4, 4, 6), (6, 5, 6), (7, 6, 6), n=6)
ROCK_NEAR = ramp((1, 1, 3), (2, 2, 4), (4, 3, 4), (5, 4, 4), (6, 5, 4), n=8)
