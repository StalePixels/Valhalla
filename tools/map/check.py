#!/usr/bin/env python3
"""Checks the map of the tape, map.json, and decodes its items to build/map/.

It stops when an item is outside the file or shares bytes with another one, when a
block's checksum is wrong, or when a table points to something that is not there. At
the end it lists the bytes that are in no item. It needs the file in original/."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from PIL import Image
import texts

OUT = os.path.join(ROOT, 'build', 'map')
WORDS, PEOPLE, PLACES, SPECIAL = 40630, 43769, 44557, 46362


def cells(data, at, count):
    im = Image.new('1', (count * 9, 8))
    for i in range(count):
        for y in range(8):
            for x in range(8):
                im.putpixel((i * 9 + x, y), data[at + i * 8 + y] >> (7 - x) & 1)
    return im


def screen(data, at):
    im = Image.new('1', (256, 192))
    for y in range(192):
        for x in range(256):
            im.putpixel((x, y), data[at + ((y & 0xC0) << 5 | (y & 7) << 8 | (y & 0x38) << 2 | x >> 3)] >> (7 - (x & 7)) & 1)
    return im


def main():
    data = open(texts.TAPE, 'rb').read()
    items = json.load(open(os.path.join(HERE, 'map.json')))['items']
    os.makedirs(OUT, exist_ok=True)
    used = bytearray(len(data))
    for it in items:
        for p in it['pieces']:
            a, b = p['offset'], p['offset'] + p['length']
            if b > len(data):
                sys.exit(f"{it['id']}: outside the file")
            if any(used[a:b]):
                sys.exit(f"{it['id']}: shares bytes with another item")
            used[a:b] = b'\1' * (b - a)
            if it['kind'] == 'cells':
                cells(data, a, it['count']).save(os.path.join(OUT, it['id'].replace('/', '_') + '.png'))
            if it['kind'] == 'screen':
                screen(data, a).save(os.path.join(OUT, 'loading_screen.png'))
    for at, n in ((70, 203), (304, 6912), (7247, 12185), (19463, 28480)):
        x = 0
        for b in data[at - 1:at + n + 1]:
            x ^= b
        if x:
            sys.exit(f'the block at {at}: wrong checksum')
    word = [data[WORDS + 11 * i:WORDS + 11 * i + 11] for i in range(255)]
    if any(w[0] > 9 for w in word):
        sys.exit('a word is too long')
    for i in range(39):
        p = data[PEOPLE + 20 * i:PEOPLE + 20 * i + 20]
        if not 1 <= p[12] <= 81 or p[13] > 31 or any(t and not word[t - 1][0] for t in p[:12]):
            sys.exit(f'person {i + 1}: a place, a column or a thing that is not there')
    for i in range(81):
        p = data[PLACES + 18 * i:PLACES + 18 * i + 18]
        if p[0] > 128 + 36 or 8 < p[0] <= 128 or p[2] > 81 or any(p[j] and (not word[p[j] - 1][0] or 32 <= p[j + 1] < 255) for j in range(5, 17, 2)):
            sys.exit(f'place {i + 1}: a land, a ring or a thing that is not there')
    for i in range(36):
        s = data[SPECIAL + 9 * i:SPECIAL + 9 * i + 9]
        if not 1 <= s[0] <= 8 or any(t and not word[t - 1][0] for t in s[2:4]):
            sys.exit(f'special place {i + 1}: a land or a need that is not there')
    with open(os.path.join(OUT, 'texts.txt'), 'w') as f:
        for n, at, k in texts.items():
            if data[at - 1] != 0x22 or data[at + k] != 0x22:
                sys.exit(f'text {n}: not at {at}')
            f.write(f'{n} {data[at:at + k].decode("latin1")}\n')
    free, at = [], None
    for i, u in enumerate(used + b'\1'):
        if not u and at is None:
            at = i
        elif u and at is not None:
            free.append(f'{at}:{i - at}')
            at = None
    print(len(items), 'items are right. In no item:', ' '.join(free) or 'nothing')


if __name__ == '__main__':
    main()
