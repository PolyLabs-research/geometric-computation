"""Finite geometric computation examples. Only the Python standard library is used."""

from functools import cache
from itertools import product


def exchange(free, low, high):
    """Reflect a feasible integer interval, keeping low+high and free+high fixed."""
    new_high = min(free, low)
    return free + high - new_high, low + high - new_high, new_high


def contact(state, free):
    a, b, c = state
    free, a, b = exchange(free, a, b)
    free, b, c = exchange(free, b, c)
    return (a, b, c), free


def trace(state, supplies):
    """Include both endpoints so that a return can be checked without a drawing."""
    states, outputs = [state], []
    for free in supplies:
        state, emitted = contact(state, free)
        states.append(state)
        outputs.append(emitted)
    return states, outputs


def compare(k, size, x, y):
    return trace((2*k, 0, size-2*k), [0, 2*k*x, (size-k)*y, k, k])


def read(state, k, z):
    return trace(state, [k+z, 0, k, k])


def sweep(sites, length):
    """One ascending sweep of the chain. Positions and free supply sum to length."""
    counts = [0] * (length+1)
    for pos in sites:
        counts[pos] += 1
    free = length - sum(sites)
    for i in range(length):
        free, counts[i], counts[i+1] = exchange(free, counts[i], counts[i+1])
    return tuple(i for i, count in enumerate(counts) for _ in range(count))


SITES = tuple((i, j) for i in range(20) for j in range(i, 39-i))


def section(length):
    """Next visit to a triple (0,i,j) with i+j at most 38."""
    result = {}
    for pair in SITES:
        p = sweep((0, *pair), length)
        while p[0] or sum(p) > 38:
            p = sweep(p, length)
        result[pair] = p[1:]
    return result


def inverse(mapping):
    if set(mapping) != set(mapping.values()):
        raise ValueError("The map must be a permutation")
    return {v: k for k, v in mapping.items()}


@cache
def rotations():
    black = section(38)
    back = inverse(black)
    white = {p: back[q] for p, q in section(41).items()}
    return black, white


def matching(row, reflected=False):
    """Relabel a copy of the boundary, leaving all interior sites fixed."""
    d = {p: p for p in SITES}
    if len(row) == 3:
        groups = [(22, 33), (3, 14), (2, 24), (4, 15)]
        flags = (1, *row)
    else:
        groups = [(3, 36), (17, 28), (12, 34), (4, 15)]
        flags = (1, *row[1:])
        # Keep the image of 11 fixed when testing the excluded orientations.
        tri = (11, 22, 33)
        step = -1 if reflected else 1
        for i, j in enumerate(tri):
            d[0, j] = (0, tri[(row[0]+step*i) % 3])
    for active, (a, b) in zip(flags, groups, strict=True):
        if active:
            d[0, a], d[0, b] = (0, b), (0, a)
    return d


def cycles(permutation):
    inverse(permutation)
    seen, result = set(), []
    for start in permutation:
        if start in seen:
            continue
        part, site = [], start
        while site not in seen:
            part.append(site)
            seen.add(site)
            site = permutation[site]
        result.append(part)
    return sorted(result, key=len, reverse=True)


def orbits(row, reflected=False):
    black, white = rotations()
    d = matching(row, reflected)
    back = inverse(d)
    return cycles({p: black[d[white[back[p]]]] for p in SITES})


def examples(arity):
    """For arity 2 use (s,x,y). For arity 3 use (s,x,y,z)."""
    return {row: int(len(orbits(row)) == 1)
            for row in product(range(arity), *([range(2)] * arity))}
