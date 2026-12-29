#!/usr/bin/env python3
"""Paints the 8x8 cells of the figures and things, art/cell/*.png, from the original in original/.

Each pixel that the original sets gets a material. The colours of the materials
are those of the character: src/show/colours.h, which this program writes too.
It has rules by row and column, and no shape."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'map'))
from PIL import Image
from cells import FILE_AT, FIRST, GROUPS

EDGE, SKIN, SKIN2, CLEAR, HAIR, HAIR2, TOP, TOP2, LEG, LEG2, BOOT, STEEL, STEEL2, GOLD, WHITE, RED = range(16)
NAMES = 'edge skin skin2 clear hair hair2 top top2 leg leg2 boot steel steel2 gold white red'.split()

# The colours as RGB, 0 to 7. What everybody shares:
BASE = {EDGE: (1, 0, 1), SKIN: (7, 5, 3), SKIN2: (6, 3, 2), CLEAR: (7, 0, 7), HAIR: (3, 1, 0), HAIR2: (5, 3, 1), TOP: (1, 3, 6), TOP2: (0, 1, 4),
        LEG: (5, 4, 2), LEG2: (3, 2, 1), BOOT: (3, 1, 0), STEEL: (6, 7, 7), STEEL2: (3, 4, 5), GOLD: (7, 6, 0), WHITE: (7, 7, 7), RED: (6, 1, 0)}
# hair, light hair, top, dark top, leg, dark leg
WHO = {
    1: ('531 742', '622 401', '442 221'),     # you
    2: ('100 310', '162 031', '321 210'),     # Loki: green, black hair
    3: ('566 777', '236 114', '334 112'),     # Odin: grey, deep blue
    4: ('620 741', '702 401', '334 112'),     # Thor: red hair, red tunic
    5: ('741 763', '773 552', '555 333'),     # Boldir: bright
    6: ('631 752', '625 402', '737 415'),     # Saga
    7: ('310 531', '541 320', '431 210'),     # Kon
    8: ('100 211', '435 213', '221 110'),     # Kir
    9: ('410 621', '340 120', '432 211'),     # Thudd
    10: ('101 213', '313 102', '202 101'),    # Hel: violet and black
    11: ('741 763', '066 034', '055 023'),    # Talis
    12: ('222 444', '334 112', '222 111'),    # Gore, a wolf
    13: ('060 370', '352 031', '773 551'),    # Nidhog, a green dragon
    14: ('752 773', '773 552', '761 540'),    # Idun: gold
    15: ('641 752', '577 355', '446 223'),    # Heimdal: white and blue
    16: ('531 742', '636 314', '433 221'),    # Bragi
    17: ('211 332', '433 221', '322 111'),    # Drudge
    18: ('420 631', '520 310', '321 110'),    # Gripe
    19: ('521 732', '064 032', '431 210'),    # Alvin
    20: ('700 730', '611 301', '762 541'),    # Nasher, a red dragon
    21: ('101 212', '404 202', '221 110'),    # Rankle
    22: ('730 752', '740 520', '236 113'),    # Boogi
    23: ('520 731', '747 524', '363 141'),    # Mary
    24: ('000 111', '222 111', '221 110'),    # Klepto: all in grey
    25: ('643 764', '347 125', '431 220'),    # Od
    26: ('410 621', '554 332', '422 211'),    # Tyr
    27: ('444 666', '557 335', '446 224'),    # Mistra
    28: ('310 531', '451 230', '321 110'),    # Snor
    29: ('420 631', '731 510', '332 111'),    # Glut
    30: ('200 311', '532 311', '221 110'),    # Grunt
    31: ('100 211', '413 201', '211 100'),    # Krank
    32: ('510 721', '253 131', '331 210'),    # Klout
    33: ('302 513', '460 230', '313 101'),    # Leer
    34: ('240 460', '642 421', '431 220'),    # Bug
    35: ('377 577', '357 135', '677 455'),    # Skadi, an ice dragon
    36: ('420 641', '531 310', '420 210'),    # Frantic, a wolf
    37: ('555 777', '666 444', '555 333'),    # Gastro, a wolf
    38: ('050 270', '360 130', '770 530'),    # the snake
    39: ('001 113', '113 001', '112 001'),    # the raven
}


def digits(s):
    return tuple(int(c) for c in s)


def colours(who):
    c = dict(BASE)
    if who in WHO:
        for (a, b), t in zip(((HAIR, HAIR2), (TOP, TOP2), (LEG, LEG2)), WHO[who]):
            c[a], c[b] = map(digits, t.split())
    return [c[i] for i in range(16)]


def material(kind, i, r, c):
    """The material of row r, column c in cell i of a kind."""
    if kind == 'man':                       # looks to the left
        if i == 0:
            return HAIR2 if r <= 5 and c == 3 else HAIR if r <= 5 or c >= 4 else SKIN
        if i in (1, 10):                    # the trunk; 10 has an arm up
            if r == 0:
                return SKIN2
            if c <= 1 or (i == 1 and c >= 6) or (i == 10 and c >= 6):
                return SKIN if r >= 5 else TOP2
            return BOOT if r == 7 else TOP2 if c >= 4 else TOP
        if i >= 11:                         # a skirt
            return LEG if r == 4 else (TOP2 if c >= 4 else TOP) if r < 4 else BOOT if r == 7 else SKIN2
        return BOOT if r >= 6 else LEG2 if c >= 4 else LEG
    if kind == 'dwarf':                     # looks to the right
        if i <= 1:
            if r <= 2:
                return RED
            if r == 3:
                return SKIN if c >= 5 else HAIR
            if c >= 6 or (i == 1 and r >= 6 and c >= 6):
                return SKIN
            if r <= 5 and c >= 4:
                return HAIR2                # the beard
            return TOP if c >= 4 else TOP2
        return BOOT if r >= 6 else LEG if c >= 4 else LEG2
    if kind == 'giant':                     # looks to the right
        if i == 0:
            return TOP2 if r == 7 and c <= 2 else TOP if r == 7 else SKIN if c >= 5 and r >= 4 else HAIR2 if r == 3 else HAIR
        if i == 1:
            return SKIN if r >= 6 and c >= 7 else BOOT if r == 7 else TOP2 if c <= 2 else HAIR2 if r == 0 and c >= 4 else TOP
        return BOOT if r >= 6 else LEG if c >= 5 else LEG2
    if kind == 'dragon':                    # looks to the right
        if i == 1:
            return WHITE if r in (2, 3) else TOP
        if i == 2:
            return HAIR if c <= 4 and r in (1, 3, 6) else TOP2 if r >= 6 else TOP
        if i == 3:
            return WHITE if c >= 6 else TOP2
        if i == 4:
            return LEG if c >= 5 else TOP
        if i == 5:
            return HAIR if r <= 1 or c + r <= 4 else HAIR2 if r == 2 else TOP
        if i in (6, 10):
            return HAIR if c <= (6 if i == 6 else 1) else TOP2
        if i in (7, 8):
            return WHITE if r == 7 and c >= 5 else LEG if r <= 4 else TOP2
        return WHITE if r == 7 else TOP2 if c >= 4 or r >= 4 else TOP
    if kind == 'wolf':
        return HAIR2 if r == 0 or (r == 1 and i >= 5) else RED if i < 5 and r == 2 and c >= 6 else TOP2 if r >= 6 else TOP if r >= 4 else HAIR
    if kind == 'snake':
        return RED if i == 0 and c <= 4 else TOP if c // 2 % 2 else LEG
    if kind == 'raven':
        return GOLD if r == 0 and c >= 6 else TOP2 if r >= 5 else HAIR2 if c >= 5 else HAIR
    if kind == 'thing':
        if i == 0:
            return STEEL2 if r >= 4 else STEEL                                      # helmet, worn
        if i in (1, 5, 10):
            return GOLD if (r >= 6 and c <= 1) or (i == 5 and c <= 1) else STEEL    # sword
        if i in (4, 6, 11):
            return GOLD if (i == 4 and c <= 3) or (i != 4 and c <= 4) else STEEL    # axe
        if i in (2, 3):
            return STEEL if c >= 6 or r == 0 else RED                               # shield
        return {7: GOLD, 8: STEEL2, 9: GOLD if r < 5 else RED, 12: BOOT if r >= 6 else HAIR2, 13: WHITE if r <= 2 else RED,
                14: STEEL, 15: GOLD, 16: GOLD}.get(i, STEEL)
    if kind.startswith('dead_'):
        k = kind[5:]
        if k == 'dragon':
            return WHITE if r == 7 and i == 3 else HAIR if r <= 1 else TOP2 if r >= 5 else TOP
        if k in ('wolf', 'snake', 'raven'):
            return material(k, 1, min(r, 4), 3)
        return HAIR if i == 0 and c <= 1 else SKIN if i == 0 and c <= 3 else BOOT if i == (1 if k == 'dwarf' else 2) and c >= 4 else TOP if r <= 6 else TOP2
    if kind == 'eat':
        return SKIN
    if kind == 'drink':
        return SKIN if i in (1, 3, 5) else RED if r <= 4 else GOLD
    if kind.startswith('chest'):
        if kind == 'chest_open' and r < 4:
            return BOOT if r > 0 else HAIR2
        return GOLD if r in (0, 7) or c in ((0,) if i == 0 else (7,)) else HAIR2 if r < 4 else HAIR
    if kind.startswith('shut') or kind.startswith('open'):
        return GOLD if r in (0, 7) and i else HAIR2 if c % 4 else HAIR
    if kind == 'flag':
        return GOLD if c == 0 else RED
    return (GOLD if (r + c) % 3 else RED) if i == 0 else (WHITE if r % 2 else GOLD)


def main():
    code = open(os.path.join(ROOT, 'original', 'Valhalla (299).tzx'), 'rb').read()[FILE_AT:]
    os.makedirs(os.path.join(ROOT, 'art', 'cell'), exist_ok=True)
    pal = []
    for i in range(256):
        pal += [round(v * 255 / 7) for v in (colours(1)[i] if i < 16 else (0, 0, 0))]
    pal[227 * 3:228 * 3] = [255, 0, 255]
    for kind, at, count, step in GROUPS:
        for i in range(count):
            im = Image.new('P', (8, 8), 227)
            im.putpalette(pal)
            for r in range(8):
                b = code[at + i * step - FIRST + r]
                for c in range(8):
                    if b >> (7 - c) & 1:
                        im.putpixel((c, r), material(kind, i, r, c))
            im.save(os.path.join(ROOT, 'art', 'cell', f'{kind}{i}.png'))
    out = ['/* Made by tools/art/figures.py: 16 colours for each person, RRRGGGBB and the low bit of blue.',
           ' * Row 0 is for the things. */', 'static const uint8_t colours[40][32] = {']
    for who in range(40):
        row = []
        for r, g, b in colours(who):
            row += [f'0x{r << 5 | g << 2 | b >> 1:02X}', str(b & 1)]
        out.append('    { ' + ', '.join(row) + ' },')
    open(os.path.join(ROOT, 'src', 'show', 'colours.h'), 'w').write('\n'.join(out) + '\n};\n')


if __name__ == '__main__':
    main()
