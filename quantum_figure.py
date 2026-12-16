"""Redraw the Bell comparison from its six records."""
from itertools import product
from math import sqrt

from figures import Figure, BLUE, GOLD, GRID, INK, MINT, PAPER, PLATE, SUB
from quantum import AXES, chsh, dot


def draw():
    a, c = AXES[:2]
    records = [(i, sign, sign*a[i], -sign*c[i]) for i, sign in product(range(3), (1, -1))]
    sharp = chsh(-dot(a, a), -a[2]/sqrt(3), -dot(c, a), -c[2]/sqrt(3))
    f = Figure(5, 'How far can a shared choice go?',
               'For 000 and 001, four records give opposite replies. The face mixture reaches '
               'the local limit of 2. A sharp measurement requires 2.488034.', 450)
    f.line(577, 110, 577, 410, GRID, 1.5)
    f.text(45, 138, 'Six equally likely records', 25, PAPER, 700)
    for y, name in [(195, 'Position'), (249, 'Alice  000'), (301, 'Bob   001')]:
        f.text(45, y, name, 21, SUB)
    for k, (j, sign, left, right) in enumerate(records):
        x = 203 + k*60
        f.box(x-26, 165, 52, 157, PLATE, 8)
        f.mid(x, 195, str(j+1)+('+' if sign==1 else '−'), 19, BLUE, 700)
        for y, value in [(241, left), (293, right)]:
            f.dot(x, y, 18, MINT if value==1 else GOLD)
            f.mid(x, y+8, '+' if value==1 else '−', 24, INK, 700)
    n = sum(u != v for _, _, u, v in records)
    f.text(45, 385, f'{n} of 6 give opposite replies', 23, PAPER, 700)
    f.text(620, 138, 'CHSH score for the singlet', 25, PAPER, 700)
    for y, label, value, colour in [(193, 'Face mixture', 2, MINT), (292, 'Sharp direction', sharp, GOLD)]:
        f.text(620, y, label, 21, SUB)
        f.box(620, y+16, 137*value, 25, colour, 4)
        f.text(1111, y+37, f'{value:.6f}' if value > 2 else '2', 22, colour, 700, 'end')
    f.line(894, 179, 894, 346, PAPER, 2, stroke_dasharray='5 6')
    f.mid(894, 385, 'Local limit  2', 23, PAPER, 700)
    f.save('quantum')


if __name__ == '__main__':
    draw()
