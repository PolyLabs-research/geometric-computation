"""Fit a two-read policy and enumerate the separate cube problem."""

from collections import defaultdict
from fractions import Fraction
from itertools import permutations, product


def fit(rows):
    """Keep only unambiguous addresses. A missing leaf has no predicted label."""
    axes = range(len(next(iter(rows))))
    roots = {}
    for first in axes:
        branches = {}
        for value in sorted({r[first] for r in rows}):
            options = {}
            for second in axes:
                if second == first:
                    continue
                leaves = defaultdict(set)
                for point, label in rows.items():
                    if point[first] == value:
                        leaves[point[second]].add(label)
                if all(len(labels) == 1 for labels in leaves.values()):
                    options[second] = {x: next(iter(labels)) for x, labels in leaves.items()}
            if not options:
                break
            branches[value] = options
        else:
            roots[first] = branches
    if len(roots) != 1:
        return None
    first, = roots
    if any(len(branch) != 1 for branch in roots[first].values()):
        return None
    return first, {v: next(iter(branch.items())) for v, branch in roots[first].items()}


def predict(policy, point):
    if policy is None:
        return None
    first, branches = policy
    if point[first] not in branches:
        return None
    second, labels = branches[point[first]]
    return labels.get(point[second])


def fixed_cost(rows, order):
    """Stop the instant all remaining labels agree. Inputs have equal weight."""
    costs = []
    for point in rows:
        possible = list(rows)
        for n, axis in enumerate(order, start=1):
            possible = [r for r in possible if r[axis] == point[axis]]
            if len({rows[r] for r in possible}) == 1:
                costs.append(n)
                break
    return Fraction(sum(costs), len(rows)), max(costs)


# The cube is a separate finite model. Axis 0 is the leftmost bit.
CORNERS = tuple(product((0, 1), repeat=3))


def cube_models():
    """Assign each name to a leaf edge. At most one on each side grows to a face."""
    for root, left, right in permutations(range(3)):
        for names in permutations('abcd'):
            for extensions in product((None, 0, 1), repeat=2):
                support = [set() for _ in CORNERS]
                for side, axis in enumerate((left, right)):
                    for bit in range(2):
                        name = names[2*side + bit]
                        for i, p in enumerate(CORNERS):
                            if p[axis] == bit and (p[root] == side or extensions[side] == bit):
                                support[i].add(name)
                yield tuple(''.join(sorted(s)) for s in support), root


def observations(parity):
    visible = tuple(i for i, p in enumerate(CORNERS) if sum(p) % 2 == parity)
    groups = defaultdict(list)
    for table, root in cube_models():
        groups[tuple(table[i] for i in visible)].append((table, root))
    return visible, groups


def separates(options, questions):
    """A teacher may give any one valid name at each requested corner."""
    replies = set()
    for table, _ in options:
        for response in product(*(table[i] for i in questions)):
            if response in replies:
                return False
            replies.add(response)
    return True
