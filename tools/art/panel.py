#!/usr/bin/env python3
"""Draws the carved wood of the panel: src/show/panel.h. And from places.py the
chest or cupboard and the flags of each place: src/show/places.h."""
import math
import os

from pix import ramp
from places import PLACES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WOOD = ramp((1, 0, 0), (2, 1, 0), (4, 2, 0), (6, 4, 1), n=8)
GOLD = ramp((3, 1, 0), (5, 3, 0), (7, 6, 1), (7, 7, 5), n=6)


def knot():
    """Two strands over and under each other, 16 x 8."""
    g = [[2] * 16 for _ in range(8)]
    for x in range(16):
        g[0][x], g[7][x] = 6, 0
        a = math.sin(2 * math.pi * (x + 0.5) / 16)
        first = [(3.5 + 2.1 * a, 0), (3.5 - 2.1 * a, 1)]
        if x % 16 < 8:
            first.reverse()
        for y0, strand in first:
            for y in range(1, 7):
                d = y - y0
                if abs(d) < 1.6:
                    g[y][x] = 8 if d > 0.9 else 12 if d < -0.4 else 10
    return g


def plank(seed):
    g = [[3 + (seed + y // 4) % 2 for _ in range(8)] for y in range(8)]
    for x in range(8):
        g[7][x] = 1
        g[0][x] = 5
        if (x * 3 + seed * 5) % 7 < 3:
            g[3][x] = 2
        if (x * 5 + seed * 3) % 8 < 2:
            g[5][x] = 5
    return g


def edge(right):
    g = plank(0)
    for y in range(8):
        for i, v in enumerate((0, 8, 12, 10) if not right else (0, 8, 10, 12)):
            g[y][7 - i if not right else i] = v
    return g


def put(g):
    return [g[y][x] << 4 | g[y][x + 1] for y in range(8) for x in range(0, 8, 2)]


def line(c):
    r, g, b = (int(v) for v in c)
    return [r << 5 | g << 2 | b >> 1, b & 1]


def letters(paper, dark, light, shadow):
    rp = ramp(light, dark, n=8)
    return [paper] + [tuple(c) for c in rp] + [shadow] + [paper] * 6


def main():
    k = knot()
    tiles = [('NONE', [[15] * 8] * 8), ('KNOT', [r[:8] for r in k]), ('', [r[8:] for r in k]), ('PLANK', plank(0)), ('', plank(1)),
             ('LEFT', edge(False)), ('RIGHT', edge(True))]
    pal = (letters((1, 0, 0), (7, 4, 1), (7, 7, 5), (0, 0, 0)) + letters((1, 0, 0), (4, 2, 0), (5, 4, 2), (0, 0, 0)) +
           letters((0, 0, 1), (3, 5, 7), (7, 7, 7), (0, 0, 0)) + letters((5, 0, 0), (7, 6, 3), (7, 7, 7), (2, 0, 0)) +
           [tuple(c) for c in WOOD] + [tuple(c) for c in GOLD] + [(0, 0, 0), (0, 0, 0)] +
           letters((7, 5, 0), (0, 0, 1), (1, 0, 0), (7, 5, 0)))
    out = ['/* Made by tools/art/panel.py: the carved wood of the panel, and the colours of the tilemap. */']
    for n, (name, _) in enumerate(tiles):
        if name:
            out.append(f'#define T_{name} {n}')
    out.append('static const uint8_t panel_tiles[] = {')
    for _, g in tiles:
        out.append('    ' + ', '.join(f'0x{v:02X}' for v in put(g)) + ',')
    out += ['};', 'static const uint8_t panel_colours[] = {']
    for i in range(0, len(pal), 16):
        out.append('    ' + ', '.join(f'0x{v:02X}' for c in pal[i:i + 16] for v in line(c)) + ',')
    out.append('};\n')
    open(os.path.join(ROOT, 'src', 'show', 'panel.h'), 'w').write('\n'.join(out))
    out = ['/* Made by tools/art/panel.py from places.py: the kind of cupboard, then for each of two flags its column + 1',
           ' * and its row of pixels. */', 'static const uint8_t places[82][5] = {', '    { 0 },']
    for h in range(1, 82):
        d = PLACES[h]
        f = [v for c, r in d['flag'] for v in (c + 1, 32 + r * 8 - 8)]
        out.append('    { ' + ', '.join(map(str, ([d.get('style', 0)] + f + [0] * 4)[:5])) + ' },')
    open(os.path.join(ROOT, 'src', 'show', 'places.h'), 'w').write('\n'.join(out) + '\n};\n')


if __name__ == '__main__':
    main()
