"""Draw the four README figures from the examples with standard-library SVG."""

from itertools import combinations, permutations
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring

from inference import fit, fixed_cost, observations
from walks import compare, examples, orbits, read

OUT = Path(__file__).with_name('figures')
INK, PAPER, SUB = '#0b182b', '#f4f8ff', '#b8c9df'
MINT, GOLD, PINK = '#58e2ca', '#ffcc71', '#ff8796'
GRID, BLUE, PLATE = '#334863', '#8cbaff', '#132942'


class Figure:
    def __init__(self, number, title, description, height):
        self.svg = Element('svg', xmlns='http://www.w3.org/2000/svg',
                           width='1160', height=str(height), viewBox=f'0 0 1160 {height}',
                           role='img', **{'aria-labelledby': 'title desc'})
        SubElement(self.svg, 'title', id='title').text = title
        SubElement(self.svg, 'desc', id='desc').text = description
        self.box(0, 0, 1160, height, INK, 20)
        self.text(44, 58, title, 33, PAPER, 700)
        self.text(1116, 55, f'PL   /   0{number}', 19, SUB, 700, 'end')
        self.line(44, 84, 1116, 84, GRID, 1.5)

    def add(self, tag, **props):
        return SubElement(self.svg, tag, {k.replace('_', '-'): str(v) for k, v in props.items()})

    def text(self, x, y, label, size=24, color=PAPER, weight=400, anchor='start'):
        self.add('text', x=x, y=y, font_family='Arial, Helvetica, sans-serif',
                 font_size=size, text_anchor=anchor, font_weight=weight, fill=color).text = str(label)

    def mid(self, x, y, *args):
        self.text(x, y, *args, anchor='middle')

    def line(self, x, y, u, v, color=GRID, width=2, **attrs):
        self.add('line', x1=x, y1=y, x2=u, y2=v, stroke=color, stroke_width=width,
                 stroke_linecap='round', **attrs)

    def box(self, x, y, w, h, color, r=0):
        self.add('rect', x=x, y=y, width=w, height=h, rx=r, fill=color)

    def dot(self, x, y, radius, color, **attrs):
        self.add('circle', cx=x, cy=y, r=radius, fill=color, **attrs)

    def save(self, name):
        OUT.mkdir(exist_ok=True)
        (OUT / (name+'.svg')).write_bytes(tostring(self.svg, encoding='utf-8') + b'\n')


def mark(fig, x, y, k, r=4.6):
    if k == 0:
        fig.dot(x, y, r, MINT)
    elif k == 1:
        fig.box(x-r, y-r, 2*r, 2*r, GOLD, 1)
    else:
        fig.add('path', d=f'M{x} {y-r-1} l{r+1} {r+1} l{-r-1} {r+1} l{-r-1} {-r-1} Z', fill=PINK)


def triangle():
    f = Figure(1, 'One switch joins three cycles',
               'With s=1 and x=0, changing y from 0 to 1 joins cycles of 213, 117 and 70 sites.', 535)
    f.line(580, 110, 580, 494, GRID, 1.5)
    for y, center in enumerate((306, 854)):
        parts = orbits((1, 0, y))
        f.mid(center, 136, f's = 1   ·   x = 0   ·   y = {y}', 25, PAPER, 700)
        for k, part in enumerate(parts):
            for i, j in part:
                mark(f, center + (j-19)*13, 420-i*13, k)
        if y == 0:
            for k, part in enumerate(parts):
                pos = center + (k-1)*122
                mark(f, pos-32, 475, k, 7)
                f.mid(pos+9, 484, len(part), 25, PAPER, 700)
        else:
            mark(f, center-128, 475, 0, 7)
            f.mid(center+14, 484, f'{len(parts[0])} sites in one cycle', 23, PAPER, 700)
    f.save('cycles')


def tree():
    f = Figure(2, 'The first reading chooses the second',
               'Read s then x, y or the complement of z. Fixed orders cost more even with early stopping.', 456)
    f.line(580, 112, 580, 414, GRID, 1.5)
    rows = examples(3)
    _, branches = fit(rows)
    f.mid(307, 131, 'Three possible follow-ups', 23, SUB)
    for s, (axis, answers) in branches.items():
        x = 129+178*s
        f.line(307, 200, x, 320, BLUE, 3)
        u = 307+(x-307)*0.54
        f.dot(u, 265, 19, INK)
        f.mid(u, 273, s, 23, GOLD, 700)
        f.box(x-65, 313, 130, 55, PLATE, 11)
        var = 'sxyz'[axis]
        f.mid(x, 349, 'Read ' + var, 23, PAPER, 700)
        f.mid(x, 408, 'Return ' + (var if answers[1] else '1 − '+var), 21, MINT, 700)
    f.box(240, 165, 134, 58, BLUE, 12)
    f.mid(307, 203, 'Read s', 25, INK, 700)
    f.text(625, 131, 'Mean observations per input', 23, SUB)
    for index, arity in enumerate((2, 3)):
        data = examples(arity)
        fixed = min(fixed_cost(data, order)[0] for order in permutations(range(arity+1)))
        y = 184 + index*136
        f.text(625, y, ['Two branches', 'Three branches'][index], 22, PAPER, 700)
        for j, (name, value, color) in enumerate([('Adaptive', 2, MINT), ('Best fixed', fixed, GOLD)]):
            v = y + 35 + 35*j
            f.text(625, v, name, 20, SUB)
            f.box(750, v-16, 94*float(value), 17, color, 4)
            f.text(765+94*float(value), v, f'{float(value):g}', 22, color, 700)
    f.save('reading')


def memory():
    f = Figure(3, 'A comparison that survives a read',
               'Each bar contains sixteen pieces. The initial counts return after four contacts. '
               'The third emission is zero or three. The fourth copies the setting.', 535)
    for x, name, color in zip([55, 235, 426], ['Low', 'Middle', 'High'], [MINT, BLUE, GOLD]):
        f.box(x, 110, 19, 19, color, 4)
        f.text(x+31, 127, name, 21, SUB)
    f.text(1100, 127, '16 pieces   /   input value 3', 21, SUB, 400, 'end')
    f.line(580, 155, 580, 507, GRID, 1.5)
    for p, center in enumerate((306, 854)):
        initial = compare(4, 16, p, 0)[0][-1]
        path, outputs = read(initial, 4, 3)
        f.mid(center, 192, ['Equal bits    ·    Block', 'Different bits    ·    Pass'][p], 25, PAPER, 700)
        for index, counts in enumerate(path):
            x = center + (index-2)*98
            h = 394
            for count, color in zip(counts, (MINT, BLUE, GOLD)):
                for _ in range(count):
                    h -= 10
                    f.box(x-32, h, 64, 8, color, 1.5)
            f.mid(x, 219, ['Start', '1', '2', '3', '4'][index], 18, SUB)
        f.mid(center-196, 438, 'Out', 21, SUB)
        for i, n in enumerate(outputs):
            x = center+(i-1)*98
            f.mid(x, 438, n, 26, [PAPER, PAPER, MINT, GOLD][i], 700)
            if i > 1:
                f.mid(x, 478, ['Answer', 'Copy'][i-2], 20, [MINT, GOLD][i-2], 700)
    f.save('memory')


def cube():
    f = Figure(4, 'Ask at the opposite corner',
               'The four even corners show ac, b, d and c. Of the four odd corners, only 111 '
               'guarantees that one more name separates the two remaining models.', 524)
    # Oblique projection. The even-parity vertices span the highlighted tetrahedron.
    pts = [(90+242*(i>>2)+134*(i>>1 & 1), 407-47*(i>>1 & 1)-192*(i & 1)) for i in range(8)]
    seen, groups = observations(0)
    evidence = ('ac', 'b', 'd', 'c')
    options = groups[evidence]
    for i, j in combinations(range(8), 2):
        if (i ^ j).bit_count() == 1:
            f.line(*pts[i], *pts[j], '#617999', 2.7)
    for face in combinations(seen, 3):
        f.add('polygon', points=' '.join(f'{pts[i][0]},{pts[i][1]}' for i in face),
              fill=BLUE, fill_opacity='.065', stroke=BLUE, stroke_opacity='.65', stroke_width=1.5)
    f.line(*pts[0], *pts[7], GOLD, 3.5, stroke_dasharray='7 8')
    for i, (x, y) in enumerate(pts):
        if i in seen or i == 7:
            f.dot(x, y, 24, GOLD if i in (0, 7) else MINT, stroke=INK, stroke_width=3)
            f.mid(x, y+8, '?' if i == 7 else evidence[seen.index(i)], 22, INK, 700)
        else:
            f.dot(x, y, 7, INK, stroke=SUB, stroke_width=2)
        if i in seen or i == 7:
            f.mid(x, 134 if i == 5 else y+50 if i%2 == 0 else y-33, f'{i:03b}', 20, PAPER, 700)
    f.line(580, 112, 580, 478, GRID, 1.5)
    f.text(626, 146, 'Four corners, five names shown', 26, PAPER, 700)
    f.text(626, 192, f'{len(options)} models fit the observations.', 23, SUB)
    f.text(626, 238, 'Flip all three bits of 000.', 23, SUB)
    f.text(626, 303, 'One reply at 111 settles the choice', 24, GOLD, 700)
    for i, (table, root) in enumerate(options):
        y = 366 + i*65
        f.dot(651, y-8, 23, MINT)
        f.mid(651, y, table[7], 24, INK, 700)
        f.text(704, y, f'Read switch {root+1} first', 24, PAPER)
    f.save('opposite')


if __name__ == '__main__':
    triangle()
    tree()
    memory()
    cube()
