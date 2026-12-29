"""Compares the logs of run.sh line by line: text, figure commands and state."""
import sys

name = sys.argv[1]
WIDTH = {'P': 40, 'M': 36, 'W': 6, 'S': 2, 'L': 2}


def read(path):
    text = open(path, encoding='latin1').read().replace('\x80', ' ')
    return [l.rstrip() for l in text.split('\n') if l]


a, b = read(sys.argv[2]), read(sys.argv[3])
if not a or not b:
    sys.exit(f'{name}: a log is empty')
orders, since = 0, []
for i, (p, q) in enumerate(zip(a, b)):
    if p.startswith('SLOW'):
        print(f'{name}: the same until the time limit, {orders} orders')
        break
    if p != q:
        print(f'{name}: DIFFERENT after {orders} orders, line {i}')
        w = WIDTH.get(p[0]) if p[1:2] == ' ' else None
        if w:
            for k in range(2, len(p), w):
                if p[k:k + w] != q[k:k + w]:
                    print(f'  {p[0]} {(k - 2) // w + 1}: original {p[k:k + w]}, ours {q[k:k + w]}')
        else:
            print(f'  original {p!r}\n  ours     {q!r}')
        print('  before:', ' | '.join(since[-10:]))
        sys.exit(1)
    if p.startswith('CMD'):
        orders += 1
        since = []
    if p[:2] in ('T ', 'g ', 'CM', 'PA'):
        since.append(p)
else:
    print(f'{name}: the same for {orders} orders, {min(len(a), len(b))} lines')
