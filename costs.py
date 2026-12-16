"""Compare observation costs on the two finite walks. Python 3.10+."""

import argparse
from fractions import Fraction
from functools import cache
from itertools import permutations

from inference import fit, predict
from walks import examples


def tree_cost(rows, costs, order=None):
    """Mean cost with early stopping. With no order, optimise each branch."""
    @cache
    def total(points, remaining):
        if len({rows[p] for p in points}) == 1:
            return 0
        choices = remaining if order is None else remaining[:1]
        totals = []
        for axis in choices:
            groups = {}
            for p in points:
                groups.setdefault(p[axis], []).append(p)
            rest = tuple(i for i in remaining if i != axis)
            # Each compatible row pays once, then follows just one child.
            below = sum(total(tuple(group), rest) for group in groups.values())
            totals.append(len(points) * costs[axis] + below)
        return min(totals)

    axes = tuple(range(len(costs))) if order is None else tuple(order)
    return Fraction(total(tuple(rows), axes), len(rows))


def compare_costs(rows, costs):
    """Return the best fixed mean and order, fitted mean and optimal tree mean."""
    policy = fit(rows)
    if policy is None:
        raise ValueError('No unique two-read rule')
    first, branches = policy
    total = 0
    for point, label in rows.items():
        if predict(policy, point) != label:
            raise ValueError('The fitted rule disagrees with the walk')
        second, _ = branches[point[first]]
        total += costs[first] + costs[second]
    fitted = Fraction(total, len(rows))
    fixed, order = min((tree_cost(rows, costs, order), order)
                       for order in permutations(range(len(costs))))
    return fixed, order, fitted, tree_cost(rows, costs)


def units(value):
    return f'{value.numerator:,}' if value.denominator == 1 else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--branches', type=int, choices=(2, 3), default=3)
    parser.add_argument('--costs', nargs='+', type=int, metavar='N',
                        help='non-negative units for s x y [z], default 1 each')
    parser.add_argument('--decisions', type=int, default=12000,
                        help='number of decisions to model, default 12000')
    args = parser.parse_args()
    names = 'sxyz'[:args.branches + 1]
    costs = args.costs or [1] * len(names)
    if len(costs) != len(names) or min(costs) < 0:
        parser.error(f'give one non-negative integer per switch in order {" ".join(names)}')
    if args.decisions <= 0:
        parser.error('decisions must be positive')

    rows = examples(args.branches)
    fixed, order, fitted, optimal = compare_costs(rows, costs)
    print(f'Equally likely inputs  {len(rows)}     Decisions  {args.decisions:,}')
    print('Read costs  ' + '  '.join(f'{n}={c}' for n, c in zip(names, costs)))
    print('One best fixed order  ' + ' '.join(names[i] for i in order))
    print(f'{"Strategy":<22} {"Mean units":>12} {"Expected total":>16}')
    for name, cost in [('Best fixed order', fixed), ('Fitted two-read rule', fitted),
                       ('Best decision tree', optimal)]:
        print(f'{name:<22} {units(cost):>12} {units(cost * args.decisions):>16}')
    delta = (fitted - fixed) * args.decisions
    if delta:
        direction = 'higher' if delta > 0 else 'lower'
        amount = '1 unit' if abs(delta) == 1 else f'{units(abs(delta))} units'
        print(f'Expected cost of the fitted rule is {amount} {direction} than the best fixed order.')
    else:
        print('The fitted rule and best fixed order cost the same.')
    print('Observation units only. Setup, computation and latency are excluded.')


if __name__ == '__main__':
    main()
