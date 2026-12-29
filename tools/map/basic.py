#!/usr/bin/env python3
"""Lists the BASIC programs and the saved variables of the original in build/map/.

The output has text of the original. It stays in build/, which git ignores."""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOKENS = ('RND INKEY$ PI FN POINT SCREEN$ ATTR AT TAB VAL$ CODE VAL LEN SIN COS TAN ASN ACS ATN '
          'LN EXP INT SQR SGN ABS PEEK IN USR STR$ CHR$ NOT BIN OR AND <= >= <> LINE THEN TO STEP '
          'DEF_FN CAT FORMAT MOVE ERASE OPEN_# CLOSE_# MERGE VERIFY BEEP CIRCLE INK PAPER FLASH '
          'BRIGHT INVERSE OVER OUT LPRINT LLIST STOP READ DATA RESTORE NEW BORDER CONTINUE DIM REM '
          'FOR GO_TO GO_SUB INPUT LOAD LIST LET PAUSE NEXT POKE PRINT PLOT RUN SAVE RANDOMIZE IF '
          'CLS DRAW CLEAR RETURN COPY').split()


def number(b):
    e, m = b[0], b[1:5]
    if e == 0:
        v = m[1] + 256 * m[2]
        return v - 65536 if m[0] else v
    mant = ((m[0] | 0x80) << 24) + (m[1] << 16) + (m[2] << 8) + m[3]
    v = mant / 2.0 ** 32 * 2.0 ** (e - 128)
    return -v if m[0] & 0x80 else v


def text(body):
    out, i, quote = [], 0, False
    while i < len(body):
        c = body[i]
        if c == 0x0E and not quote:
            i += 6
            continue
        if c == 0x22:
            quote = not quote
        if 0x10 <= c <= 0x15:
            out.append('{%d,%d}' % (c, body[i + 1])); i += 2; continue
        if c in (0x16, 0x17):
            out.append('{%d,%d,%d}' % (c, body[i + 1], body[i + 2])); i += 3; continue
        if c >= 0xA5:
            out.append(' ' + TOKENS[c - 0xA5].replace('_', ' ') + ' ')
        elif c == 0x7F:
            out.append('(c)')
        elif 0x20 <= c < 0x80:
            out.append(chr(c))
        else:
            out.append('{%02X}' % c)
        i += 1
    return ''.join(out)


def program(data):
    at = 0
    while at + 4 <= len(data):
        line = data[at] * 256 + data[at + 1]
        size = data[at + 2] + 256 * data[at + 3]
        yield at, line, data[at + 4:at + 4 + size - 1]
        at += 4 + size


def variables(data):
    """name, kind, offset of the item, dims, value or offset of the elements"""
    at = 0
    while at < len(data) and data[at] != 0x80:
        start, c = at, data[at]
        kind, letter = c >> 5, chr((c & 31) + 96)
        if kind == 3:
            yield letter, 'number', start, None, number(data[at + 1:at + 6]); at += 6
        elif kind == 5:
            name = letter; at += 1
            while True:
                name += chr(data[at] & 127); at += 1
                if data[at - 1] & 128:
                    break
            yield name, 'number', start, None, number(data[at:at + 5]); at += 5
        elif kind == 7:
            yield letter, 'for', start, None, [number(data[at + 1 + 5 * k:at + 6 + 5 * k]) for k in range(3)] + list(data[at + 16:at + 19]); at += 19
        else:
            size = data[at + 1] + 256 * data[at + 2]
            if kind == 2:
                yield letter + '$', 'string', start, None, data[at + 3:at + 3 + size]
            else:
                n = data[at + 3]
                dims = [data[at + 4 + 2 * k] + 256 * data[at + 5 + 2 * k] for k in range(n)]
                yield letter + ('$' if kind == 6 else ''), 'chars' if kind == 6 else 'numbers', start, dims, data[at + 4 + 2 * n:at + 3 + size]
            at += 3 + size


def main():
    name = [n for n in os.listdir(os.path.join(ROOT, 'original')) if n.lower().endswith('.tzx')][0]
    d = open(os.path.join(ROOT, 'original', name), 'rb').read()
    out = os.path.join(ROOT, 'build', 'map')
    os.makedirs(out, exist_ok=True)
    for label, at, size, prog in (('loader', 70, 203, 203), ('vdrive', 19463, 28480, 0x5021)):
        with open(os.path.join(out, label + '.bas'), 'w') as f:
            for o, line, body in program(d[at:at + prog]):
                f.write('%5d %s\n' % (line, text(body)))
        with open(os.path.join(out, label + '.var'), 'w') as f:
            for n, kind, o, dims, v in variables(d[at + prog:at + size]):
                if isinstance(v, bytes):
                    f.write('%s %s +%d %s %d bytes\n' % (n, kind, o, dims, len(v)))
                    if kind == 'numbers':
                        nums = ['%g' % number(v[k:k + 5]) for k in range(0, len(v), 5)]
                        w = dims[-1]
                        for k in range(0, len(nums), w):
                            f.write('   %d: %s\n' % (k // w + 1, ' '.join(nums[k:k + w])))
                    else:
                        w = dims[-1] if dims else max(len(v), 1)
                        for k in range(0, len(v), w):
                            f.write('   %d: %r\n' % (k // w + 1, v[k:k + w]))
                else:
                    f.write('%s %s +%d = %s\n' % (n, kind, o, v))


main()
