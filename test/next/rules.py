"""Compares the logs of rules.sh: the text, and the state at each order."""
import sys

n = sys.argv[1]


def read(path):
    out, keep = [], False
    for l in open(path, encoding='latin1'):
        l = l.rstrip()
        if l.startswith(('PASS', 'ORDER')):
            keep = l == 'ORDER'
        if l.startswith(('T', 'CMD', 'ORDER', 'DONE')) or (keep and l[:2] in ('P ', 'M ', 'W ', 'S ', 'L ', 'A ', 'H ', 'A', 'H')):
            out.append(l)
    return out


a, b = read(f'build/test/next-{n}.log'), read(f'build/test/ours-{n}.log')
orders = 0
for i, (p, q) in enumerate(zip(a, b)):
    orders += p.startswith('CMD')
    if p != q:
        k = next((j for j, (c, d) in enumerate(zip(p, q)) if c != d), min(len(p), len(q)))
        print(f'{n}: DIFFERENT after {orders} orders, at {k}: next {p[:2]}{p[max(k - 20, 2):k + 40]!r}, here {q[max(k - 20, 2):k + 40]!r}')
        sys.exit(1)
end = 'to the end' if a and a[-1] == 'DONE' else 'until the time limit'
print(f'{n}: the same for {orders} orders, {end}')
