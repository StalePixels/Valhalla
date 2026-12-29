#!/usr/bin/env python3
"""The 8x8 cells of the figures and things: writes gfx/pictures.json and src/show/cells.h.

All places are constants of the original's machine code, which is in the file at
CODE and runs at FIRST. A group of cells has a name, an address, a count and the
bytes from one to the next."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILE_AT, FIRST, SIZE = 7247, 0xD066, 12185
GROUPS = [
    ('man', 0xE96D, 17, 8), ('dwarf', 0xE9F5, 9, 8), ('dragon', 0xEA3D, 12, 8), ('giant', 0xEA9D, 9, 8),
    ('wolf', 0xEAE5, 10, 8), ('snake', 0xEB35, 3, 8), ('raven', 0xEB4D, 6, 8),
    ('thing', 0xEBBC, 17, 8),               # what they carry, and what lies about
    ('dead_man', 0xEC45, 3, 8), ('dead_dwarf', 0xEC5E, 2, 8), ('dead_dragon', 0xEC6F, 4, 8), ('dead_giant', 0xEC90, 3, 8),
    ('dead_wolf', 0xECA9, 2, 8), ('dead_snake', 0xECBA, 2, 8), ('dead_raven', 0xECCB, 2, 8),
    ('eat', 0xFA1C, 8, 10), ('drink', 0xFA6D, 9, 10),
    ('chest_open', 0xFB10, 2, 9), ('chest', 0xFB23, 2, 9),
    ('shut0', 0xED3C, 2, 9), ('shut1', 0xED4F, 2, 9), ('shut2', 0xED62, 2, 9), ('shut3', 0xED75, 1, 9),
    ('open0', 0xED7F, 3, 9), ('open1', 0xED9B, 4, 9), ('open2', 0xEDC0, 3, 9), ('open3', 0xEDDC, 2, 9),
    ('flag', 0xFBB2, 2, 8), ('bolt', 0xF686, 2, 8),
]


def main():
    pictures, lines, n = [], [], 0
    for name, at, count, step in GROUPS:
        lines.append(f'#define C_{name.upper():12} {n}')
        for i in range(count):
            pictures.append({'id': f'cell/{name}{i}', 'region': 'code', 'address': f'0x{at + i * step:04X}', 'kind': 'bitmap',
                             'width_bytes': 1, 'height': 8, 'sets': ['figure']})
            n += 1
    lines.append(f'#define CELLS        {n}')
    table = {
        'regions': [{'name': 'code', 'page': 54, 'first': f'0x{FIRST:04X}', 'pieces': [{'file': 1, 'offset': FILE_AT, 'length': SIZE}]}],
        'groups': [{'name': 'cells', 'region': 'code', 'page': 56, 'pages': 2, 'pictures': ['cell']}],
        'sets': [{'name': 'figure', 'first': 0, 'count': 16}],
        'pictures': pictures,
        'data': [],
    }
    text = json.dumps(table, indent=1).replace('\n   ', ' ').replace('\n  }', '}')
    open(os.path.join(ROOT, 'gfx', 'pictures.json'), 'w').write(text + '\n')
    os.makedirs(os.path.join(ROOT, 'src', 'show'), exist_ok=True)
    with open(os.path.join(ROOT, 'src', 'show', 'cells.h'), 'w') as f:
        f.write('/* Made by tools/map/cells.py: the number of the first cell of each kind. */\n#ifndef CELLS_H\n#define CELLS_H\n\n')
        f.write('\n'.join(lines) + '\n\n#endif\n')
    print(n, 'cells')


if __name__ == '__main__':
    main()
