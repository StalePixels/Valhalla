#!/usr/bin/env python3
"""Writes src/rules/texts.h: the place of each text of the game in the original file.

The tape is always the same file, so each place is a constant. The header has
offsets and lengths, and no text. This program needs the file in original/."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAPE = os.path.join(ROOT, 'original', 'Valhalla (299).tzx')
# name, offset, length
TEXTS = '''THE 19790 4;SOME 19876 4;HAVE 20109 5;HAS 20123 4;ARE 20156 4;IS 20169 3;WHAT 21256 5;MARY 21285 21;ASK 21561 3
DEALING 22464 21;NOTC 22497 6;BUYING 22544 22;NOMONEY 22680 20;SILLY 22729 15;NOSELL 22907 17;MUSTOFFER 22993 25;SAYS 23061 7
NOTENOUGH 23079 14;ACCEPTS 23117 9;ISSHUT 23352 8;DRAWN 24726 19;DEFEAT 24851 6;KILL 24925 4;TOOCLOSE 25928 20;NORING 26358 25
ISOPEN 27815 16;NOTSTRONG 27891 27;SORRY 28129 7;ALREADYSHUT 28288 16;NOSENSE 28402 25;AND 29371 4;CROWN 29403 6;NOMON 29439 12
NOTHING 29469 7;IN 30550 4;HALL 30610 5;WHICH 30633 14;ICY 30669 12;MARSH 30691 7;PLAIN 30708 7;LAKES 30726 16;FOREST 30753 8
MOUNTS 30772 13;CAVE 30796 6;HELL 30827 4;MIDGARD 30846 7;ASGARD 30885 6;REFUSES 32150 7;TO_ 32187 4;WITH 32277 4;FROM 32297 4;TO 32316 2
AT 32333 2;INW 32354 2;FOR 32376 3;CONGRATS 33060 19;HUNGER 33858 9;DIE 34329 3;LEAVES 35276 8;ARRIVES 35359 9;PAUSED 35537 32
SAVED 35628 20;CNOTHING 35919 9;INTHE 35939 7;EMPTY 35976 22;YOUCANGO 36451 11;RINGWAY 36566 24;YOUNEED 36691 9;SHELP 36746 8
MUSTNOT 36771 18;NOTPRESENT 36822 21;IFWISH 36872 18;NOWAY 37014 27;OR_ 37079 3;LEADSTO 37142 21;FEELING 37230 8;STRONG 37273 7
WEAK 37294 5;VERY 37326 5;GETTING 39026 15;NEEDEAT 39047 28;CANTCARRY 39354 13;NOROOM 39389 18;NO_ 39429 4;STEALS 39448 14
NOTBOX 39484 19;ISNOTHERE 39520 12;THEREISNO 39544 12;HERE 39566 5;AWEAPON 39603 8;ASHIELD 39640 8;AHELMET 39667 8;ALREADY 39693 8
ONLY 39718 6;CROWNS 39734 7;NOMONEY2 39756 9;NOMONHERE 39773 22;ONLYHERE 39803 15;CROWNSHERE 39828 12;THEWAY 39848 8;BLOCKED 39868 11
CANT 39894 7;MONEY 39930 5;NOTSTRONG2 39956 18'''


def items():
    for t in TEXTS.replace('\n', ';').split(';'):
        n, o, l = t.split()
        yield n, int(o), int(l)


if __name__ == '__main__':
    data = open(TAPE, 'rb').read()
    out = ['/* Made by tools/map/texts.py: where each text is in the original file. */', '#ifndef TEXTS_H', '#define TEXTS_H', '']
    for n, o, l in items():
        if data[o - 1] != 0x22 or data[o + l] != 0x22:
            sys.exit(f'{n}: no text of {l} characters at {o}')
        out.append(f'#define T_{n} {o}U, {l}')
    out += ['', '#endif', '']
    open(os.path.join(ROOT, 'src', 'rules', 'texts.h'), 'w').write('\n'.join(out))
