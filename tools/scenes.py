#!/usr/bin/env python3
"""Packs the pictures of the places for the end of the NEX.

usage: scenes.py pack OUTDIR PNG ...     art/loc/NNN.png -> OUTDIR/NNN.scn
       scenes.py join OUT SCN ...

A picture is 320 x 168. Layer 2 has 256 rows, column after column, so each 8K page
has 32 columns, and the rows under the picture are 0. A .scn file is the palette,
512 bytes in the 9-bit form, the lengths of ten zx7 streams, 2 bytes each, and the
streams. The joined file ends with a table of 82 places of 4 bytes, from place 0:
negative offsets from the end of the file.

zx7 runs in z88dk's Docker image, $Z88DK_IMAGE or z88dk/z88dk:latest. The PNGs come
from tools/art/draw.py."""
import os
import re
import struct
import subprocess
import sys
import tempfile

from PIL import Image

IMAGE = os.environ.get('Z88DK_IMAGE', 'z88dk/z88dk:latest')
W, H, PAGE = 320, 168, 8192


def convert(path):
    im = Image.open(path)
    if im.size != (W, H) or im.mode != 'P':
        sys.exit(f'{path}: not {W} x {H} with a palette')
    px, rgb = im.tobytes(), im.getpalette() + [0] * 768
    pixels = b''.join(px[x::W] + bytes(256 - H) for x in range(W))
    pal = bytearray()
    for i in range(256):
        r, g, b = (round(v * 7 / 255) for v in rgb[3 * i:3 * i + 3])
        pal += bytes((r << 5 | g << 2 | b >> 1, b & 1))
    for i in set(px):
        if pal[2 * i] == 0xE3:
            sys.exit(f'{path}: index {i} has the transparent colour')
    return pixels, bytes(pal)


def pack(folder, paths):
    os.makedirs(folder, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        pals = {}
        for path in paths:
            n = re.fullmatch(r'(\d{3})\.png', os.path.basename(path))[1]
            pixels, pals[n] = convert(path)
            for p in range(10):
                open(f'{tmp}/{n}_{p}', 'wb').write(pixels[p * PAGE:(p + 1) * PAGE])
        subprocess.run(['docker', 'run', '--rm', '--user', f'{os.getuid()}:{os.getgid()}', '-v', f'{os.path.abspath(tmp)}:/w', '-w', '/w', IMAGE,
                        'sh', '-c', 'ls | xargs -P "$(nproc)" -n 1 z88dk-zx7 > /dev/null'], check=True)
        for n, pal in pals.items():
            streams = [open(f'{tmp}/{n}_{p}.zx7', 'rb').read() for p in range(10)]
            open(f'{folder}/{n}.scn', 'wb').write(pal + struct.pack('<10H', *map(len, streams)) + b''.join(streams))


def join(out, paths):
    table, body = [0] * 82, b''
    end = 4 * len(table) + sum(map(os.path.getsize, paths))
    for path in paths:
        table[int(os.path.basename(path)[:3])] = len(body) - end
        body += open(path, 'rb').read()
    open(out, 'wb').write(body + struct.pack('<82i', *table))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ('pack', 'join'):
        sys.exit(__doc__)
    {'pack': pack, 'join': join}[a[0]](a[1], a[2:])
