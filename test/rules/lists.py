#!/usr/bin/env python3
"""lists.py SEED COUNT [WORLD [near]]: random orders, as numbers of words. A list line has the words, "#n" for a
number of crowns, and "+n" for n passes of the world after the order."""
import random
import sys

r = random.Random(int(sys.argv[1]))
world = int(sys.argv[3]) if len(sys.argv) > 3 else 0
people = list(range(2, 40))
things = [63, 64, 65, 66, 67, 69, 70, 71, 72, 76, 77, 78, 79, 80, 82, 83, 85, 87, 96]
ways = list(range(88, 96))
T, P, W = lambda: r.choice(things), lambda: r.choice(people), lambda: r.choice(ways)
C = lambda: f'#{r.choice([1, 5, 20, 100, 300])}'
if sys.argv[4:] == ['near']:            # those who are at the start, and what they have
    people = [2, 4, 14, 33, 35] * 7 + [23]
    things = [63, 65, 67, 83, 96, 70, 87, 80, 79, 85, 71, 66]
kinds = [
    (10, lambda: [W()]), (3, lambda: [101, W()]), (2, lambda: [101, 154, r.choice([P(), T()])]), (9, lambda: [r.choice([103, 104]), T()]),
    (2, lambda: [103, C(), 97]), (5, lambda: [108, T()]), (2, lambda: [108, C(), 97]), (3, lambda: [r.choice([105, 106, 107]), P()]),
    (2, lambda: [107, P(), 153, r.choice([63, 64, 67, 69])]), (4, lambda: [109, T(), 168, 154, r.choice([P(), P(), T()])]), (1, lambda: [110]),
    (3, lambda: [112, T(), 172, r.choice([68, 73])][:2] + [154, r.choice([68, 73])]), (4, lambda: [114, 70]), (2, lambda: [114]), (4, lambda: [118, 96]), (1, lambda: [118]),
    (4, lambda: [115, T(), 154, P()]), (3, lambda: [115, P(), T()]), (2, lambda: [115, C(), 97, 154, P()]),
    (4, lambda: [102, P(), C(), 97, 160, T()]), (2, lambda: [102, T(), 154, P(), 160, T()]), (2, lambda: [C(), 97]),
    (3, lambda: [116, T(), 155, P(), 160, C()]), (3, lambda: [117, T(), 154, P()]), (3, lambda: [119, r.choice([68, 73])]),
    (3, lambda: [r.choice([121, 122]), r.choice([68, 73])]), (3, lambda: [120, P()]), (3, lambda: [103, T(), 155, r.choice([68, 73])]),
    (4, lambda: [P(), r.choice([103, 108, 118, 114]), T()]), (3, lambda: [P(), 115, T(), 154, 99]), (2, lambda: [P(), 106, P()]), (2, lambda: [P(), 101, W()]),
    (1, lambda: [P(), 117, T(), 154, 99, 160, C()]), (1, lambda: [P(), 116, T(), 155, 99]),
    (2, lambda: [r.choice([132, 133])]), (3, lambda: [136]), (3, lambda: [138]), (3, lambda: [143]), (3, lambda: [144]), (3, lambda: [145]), (2, lambda: [146]), (1, lambda: [242]),
    (1, lambda: [r.randint(1, 255) for _ in range(r.randint(1, 4))]),
]
bag = [k for n, k in kinds for _ in range(n)]
for _ in range(int(sys.argv[2])):
    print(*r.choice(bag)(), *([f'+{r.randint(1, world)}'] if world and r.random() < 0.5 else []))
