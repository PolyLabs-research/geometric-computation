"""Run all finite checks with Python 3.10+ from this directory."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product

from costs import compare_costs, tree_cost
from inference import fit, fixed_cost, observations, predict, separates
from walks import SITES, compare, examples, exchange, orbits, read, rotations


def memory():
    for triple in product(range(17), repeat=3):
        assert exchange(*exchange(*triple)) == triple
    count = 0
    for x, y in product(range(2), repeat=2):
        p = x ^ y
        state = compare(1, 4, x, y)[0][-1]
        for length in range(1, 9):
            for values in product(range(2), repeat=length):
                current = state
                for z in values:
                    path, outputs = read(current, 1, z)
                    current = path[-1]
                    assert current == state and outputs[2:] == [p*z, p]
                count += 1
        for z, w in product(range(5), repeat=2):
            state = compare(4, 16, x, y)[0][-1]
            assert state == ((12, 0, 4), (8, 8, 0))[p]
            for value in (z, w):
                path, outputs = read(state, 4, value)
                assert path[-1] == state
                assert outputs == [4-p*value, (2-p)*4+value, p*value, 4*p]
                state = path[-1]
    assert count == 2040
    print(f'Memory     {count:,} binary sequences and 100 scaled pairs passed')


def policies():
    assert len(SITES) == 400
    assert all(set(p.values()) == set(SITES) for p in rotations())
    for k, target in [(2, Fraction(5, 2)), (3, Fraction(3))]:
        rows = examples(k)
        assert len(rows) == (8 if k == 2 else 24)
        policy = fit(rows)
        assert policy is not None
        first, branches = policy
        assert first == 0
        for point, label in rows.items():
            s = point[0]
            assert branches[s][0] == s+1
            assert label == (point[s+1] ^ int(s == 2))
            assert len(orbits(point)) == (1 if label else 3)
            training = rows.copy()
            del training[point]
            learned = fit(training)
            assert learned == policy and predict(learned, point) == label
        # Every single observation still permits both answers.
        for axis in range(k+1):
            for value in {p[axis] for p in rows}:
                assert {b for p, b in rows.items() if p[axis] == value} == {0, 1}
        costs = [fixed_cost(rows, order) for order in permutations(range(k+1))]
        assert min(costs)[0] == target
        print(f'{k} branches  {len(rows)}/{len(rows)} omissions recovered, '
              f'{len(costs)} orders, best fixed mean {target}, adaptive 2')
        if k == 3:
            correct = sum(predict(policy, p) == int(len(orbits(p, True)) == 1)
                          for p in rows)
            assert correct == 14
            print(f'Control    {correct}/24 correct under reversed orientation')


def observation_costs():
    for k, mean in [(2, Fraction(5, 2)), (3, Fraction(3))]:
        rows = examples(k)
        unit = [1] * (k+1)
        # Check every fixed order against the independent row-by-row verifier.
        for order in permutations(range(k+1)):
            assert tree_cost(rows, unit, order) == fixed_cost(rows, order)[0]
        fixed, _, fitted, optimal = compare_costs(rows, unit)
        assert (fixed, fitted, optimal) == (mean, 2, 2)

    rows = examples(2)
    assert compare_costs(rows, [2, 1, 1]) == (3, (1, 2, 0), 3, 3)
    assert compare_costs(rows, [10, 1, 1]) == (7, (1, 2, 0), 11, 7)
    assert compare_costs(rows, [0, 0, 0]) == (0, (0, 1, 2), 0, 0)
    rows = examples(3)
    fixed, order, fitted, optimal = compare_costs(rows, [10, 1, 1, 1])
    assert order == (1, 2, 3, 0)
    assert (fixed, fitted, optimal) == (Fraction(21, 2), 11, Fraction(61, 6))
    assert (fixed*12000, fitted*12000, optimal*12000) == (126000, 132000, 122000)
    # Verify the worked tree in METHODS.md independently of the optimiser.
    counts = Counter()
    for (s, x, y, z), label in rows.items():
        if x == y == 1-z:
            answer, price = x, 3
        elif x != y and s != 2:
            answer, price = (x, y)[s], 12
        else:
            answer, price = (x, y, 1-z)[s], 13
        assert answer == label
        counts[price] += 1
    assert counts == {3: 6, 12: 8, 13: 10}
    assert sum(counts.elements()) == optimal * len(rows)
    print('Read costs  30 fixed orders, equal costs, ties and expensive selectors passed')


def stopping():
    for parity in (0, 1):
        seen, groups = observations(parity)
        hidden = sorted(set(range(8)) - set(seen))
        assert len({table for options in groups.values() for table, _ in options}) == 1296
        counts = Counter()
        for view, options in groups.items():
            marks = sum(map(len, view))
            counts[marks] += 1
            assert len(options) == {4: 6, 5: 2, 6: 1}[marks]
            if marks == 6:
                continue
            good = [i for i in hidden if separates(options, [i])]
            if marks == 5:
                double, = [i for i, names in zip(seen, view) if len(names) == 2]
                assert good == [7-double]
            else:
                assert not good
                assert all(separates(options, pair) for pair in combinations(hidden, 2))
        assert counts == {4: 24, 5: 288, 6: 576}
        if parity == 0:
            options = groups['ac', 'b', 'd', 'c']
            assert {row[7]: root+1 for row, root in options} == {'d': 1, 'b': 2}
        print(f'Parity {parity}   1,296 tables grouped into {len(groups)} views, all passed')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are enabled.')
    memory()
    policies()
    observation_costs()
    stopping()
