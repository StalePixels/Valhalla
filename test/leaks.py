#!/usr/bin/env python3
"""Looks for bytes and texts of the original in the NEX, in the pictures that it
unpacks, and in every file that git would take.

    test/leaks.py NEX

A run of 12 bytes of the tape with at least 7 different ones must not be in the NEX,
and none of 24 in a file for git, where a shorter one can be plain English."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'map'))
import texts


def main():
    tape = open(texts.TAPE, 'rb').read()
    names = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split('\n')
    files = [sys.argv[1]] + [os.path.join(ROOT, n) for n in names if n and os.path.isfile(os.path.join(ROOT, n))]
    runs = {n: {tape[i:i + n]: i for i in range(len(tape) - n) if len(set(tape[i:i + n])) > 6} for n in (12, 24)}
    bad = 0
    for name in files:
        data = open(name, 'rb').read()
        n = 12 if name.endswith('.nex') else 24
        hits = [(i, runs[n][data[i:i + n]]) for i in range(len(data) - n) if data[i:i + n] in runs[n]]
        if hits:
            bad = 1
            print(f'{os.path.relpath(name, ROOT)}: {len(hits)} places, the first at {hits[0][0]} is {hits[0][1]} of the tape')
    print(len(files), 'files,', 'BAD' if bad else 'nothing of the original')
    return bad


if __name__ == '__main__':
    sys.exit(main())
