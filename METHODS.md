# Methods and proofs

[Overview](README.md) · [Walks](walks.py) · [Inference](inference.py) · [Checks](check.py)

These examples separate three questions. A walk defines labels that an observer tries to predict. A second construction stores one bit in piece counts. The final experiment asks when a restricted family of rules can be identified. We do not assume one machine performs all three tasks.

## A reversible exchange

Let `f` be the free supply and `l, h` the counts at two neighbouring positions. Set

```text
u = min(f, l)
(f, l, h)  →  (f + h − u, l + h − u, u).
```

The totals `f + h` and `l + h` stay fixed. For these totals the feasible values of the upper count run from 0 to `min(f + h, l + h)`. The exchange sends the old upper count to the other end of its reflection about the midpoint of this interval. Applying it twice restores the original state.

## The 400 sites

Put three pieces at positions 0 through L, repetitions allowed. Start with free supply L minus the sum of their positions. In one sweep apply the exchange to each successive pair of neighbouring positions, from (0, 1) through (L − 1, L). A sweep permutes the finite state space because it is a composition of reversible exchanges.

Record visits to triples of the form (0, i, j) where 0 ≤ i ≤ j and i + j ≤ 38. Plot j horizontally and i vertically. Row i has 39 − 2i sites, so the triangle contains 39 + 37 + … + 1 = 400 sites.

For each starting site, take at least one sweep and continue until the next recorded visit. The finite permutation guarantees a return. Let B be this return map for L = 38 and T the map for L = 41. They act on the same triangle. Define the second rotation W by first applying T and then undoing B.

A matching D changes how the two copies of the triangle line up. The map we actually test is

```text
F = B ∘ D ∘ W ∘ D⁻¹.
```

Apply the rightmost operation first. With the identity matching we get T. The questions below concern **modified matchings**. A switch changes the matching, and the original sweep rule stays fixed. Label the input 1 if F has exactly one cycle and 0 otherwise.

Write j for the boundary site (0, j). In this table a pair means exchange its two sites. A binary switch activates its exchange when it is 1. Every unlisted site stays fixed.

| Matching | Always exchanged | s | x | y | z |
| --- | --- | --- | --- | --- | --- |
| Two branches | (22, 33) | (3, 14) | (2, 24) | (4, 15) | — |
| Three branches | (3, 36) | Shift (11, 22, 33) by s | (17, 28) | (12, 34) | (4, 15) |

In the second row s is 0, 1 or 2. Index the triple from zero. The shift sends index i to (s + i) modulo 3. Its inverse must undo the shift. Reading s is one categorical observation, which can convey more than a binary observation.

## Choosing the next observation

The verifier traverses F from every as-yet unvisited site until all 400 sites are accounted for. The two-branch cycle counts are

| s | xy = 00 | xy = 01 | xy = 10 | xy = 11 |
| --- | ---: | ---: | ---: | ---: |
| 0 | 3 | 3 | 1 | 1 |
| 1 | 3 | 1 | 3 | 1 |

Each row has two positive labels. The row tells us which column bit matters. The corresponding three-branch test returns x, y or 1 − z according to s.

**Fitting the rule.** The learner gets rows of switch values and binary labels. We supply the two-read tree structure as an assumption. For each potential first switch, group the rows by its value. Within each group, try each other switch as a second read. Reject a choice if a single second value would have to produce both labels. Reject a first switch if any group has no viable choice. Require a unique first switch and a unique second choice per group. Decline to predict when a choice is ambiguous or a leaf is missing.

For each omitted example the verifier fits afresh. It checks that the resulting tree agrees with the tree learned from all rows and that it predicts the omitted label. This tests reconstruction inside each finite family. The browser uses the recovered rules directly. Its cycle counts are computed separately.

**Observation cost.** A fixed strategy picks an order before seeing any values. After each observation it may stop if every compatible input has the same label. It may not skip an intermediate switch while continuing down the order. We test all 6 or 24 permutations of the columns and average within each experiment with equal weight on all rows.

Every possible value of every single column occurs with both labels. One observation therefore never suffices. The fitted rules always use two, which is optimal in this observation model. The savings against the best fixed mean are 1 − 2/2.5 = 20% and 1 − 2/3 = 33⅓%. No cost is assigned to fitting, computing a permutation or storing a rule.

### Pricing the observations

[The calculator](costs.py) assigns a non-negative integer cost to each switch. It reconstructs the cycle labels from the walks. All rows have equal weight. The learner fits its two-read rule from the labelled examples without seeing the costs. The other strategies can use the costs when choosing a reading order.

For two branches let the price of `s` be `c` and the prices of `x` and `y` be one each. Reading `s` first costs `c + 1`. Reading `x` and `y` first costs `2 + c/2` on average because they agree on four of the eight rows. The lines cross at `c = 2`.

For three branches, try `python3 costs.py --costs 10 1 1 1`. The candidate answers are `x`, `y` and `1 − z`. One way to attain the minimum starts by reading `x` and `y`.

* **They agree on 12 rows.** Read `z`. If all three answers agree, stop. Otherwise read `s`. Six rows cost 3 units each and six cost 13, for a total of 96.
* **They differ on 12 rows.** Read `s`. Only the four rows where `s = 2` require `z`. Eight rows cost 12 units each and four cost 13, for a total of 148.

That gives `(96 + 148) / 24 = 61/6` units per decision, or **122,000 units for 12,000 decisions**. The best fixed order reads `x y z s` and skips `s` on six rows, for a mean of `3 + 10 × 18/24 = 10.5`. The fitted rule always pays 11.

**Why is 61/6 the minimum?** At a node where all compatible rows have the same label, the remaining cost is zero. Otherwise a correct tree must read another switch. For each unread switch, charge its price once for every compatible row, partition the rows by the observed value, then add the minimum total for each child. Take the smallest sum. Each child has one fewer switch available, so induction gives the minimum over all deterministic trees. With a fixed order, only its next switch is eligible at each step.

This comparison gives the optimiser the entire labelled table. It measures observation cost inside the specified examples. It does not test learning on unseen workloads or predict wall-clock performance.

### An indistinguishable pair

Replace the shift on the triple with the reversed matching i ↦ (s − i) modulo 3. Both versions send index zero to s. An observer restricted to the four columns cannot detect the change.

For (s, x, y, z) = (0, 0, 0, 1) the cyclic version has cycles of lengths **198, 185 and 17**. The reversed version has one cycle of length **400**. Both yield the same four switch readings. Across the 24 paired inputs the label changes in ten cases. Any deterministic predictor using only those readings must be wrong on at least one member of each of those ten pairs.

## Retaining a comparison

A receiver has three successive positions with counts (a, b, c). One contact feeds in a free supply, applies the exchange at (a, b) and then at (b, c), and emits the remaining supply. This experiment specifies the incoming amounts explicitly.

Let k ≥ 1, choose an integer population N ≥ 4k, and start at (2k, 0, N − 2k). For bits X and Y feed in

```text
0, 2kX, (N − k)Y, k, k.
```

After the first two contacts the triple is (N, 0, 0) for X = 0 and (N − 2k, 0, 2k) for X = 1. Define U₀ = (N − k, 0, k) and U₁ = (N − 2k, 2k, 0). Applying the exchange twice per contact gives the rest of the calculation.

| XY | After contact 3 | After contact 4 | After contact 5 |
| --- | --- | --- | --- |
| 00 | (N, 0, 0) | (N − k, k, 0) | U₀ |
| 01 | (k, N − k, 0) | U₀ | U₁ |
| 10 | U₁ | U₀ | U₁ |
| 11 | (0, N − k, k) | (N − k, k, 0) | U₀ |

Write P = X XOR Y. The receiver now holds Uₚ. For any integer Z between 0 and k, feed in k + Z, 0, k, k. The resulting counts are

| Contact | From U₀ | From U₁ |
| ---: | --- | --- |
| 1 | (N − 2k − Z, 2k + Z, 0) | (N − k − Z, 0, k + Z) |
| 2 | (N, 0, 0) | (N − k − Z, k + Z, 0) |
| 3 | (N − k, k, 0) | U₀ |
| 4 | U₀ | U₁ |

In order, the emissions are **k − PZ, (2 − P)k + Z, PZ, kP**. Their sum is 3k + Z, the total input. The last row restores the initial state, so induction permits any finite sequence of reads with this supply schedule.

The checks cover all 2,040 binary sequences with lengths one through eight and all choices of X and Y at k = 1, N = 4. They also cover the 100 ways to choose two bits and two successive values at k = 4, N = 16.

## Knowing when to stop

Here a model assigns a nonempty set of valid names to each of eight corners. Switches 1, 2 and 3 are the bits from left to right. We define the family by construction.

1. Choose a first axis. Choose a different follow-up axis on each side, using the two remaining axes in either order. This gives 6 possible trees.
2. The four leaves each describe an edge, since one bit was never read. Assign the four distinct names a, b, c and d to the leaves in any of 24 orders.
3. On each side keep both edges as they are, or extend one of them across the first axis to a face. The name then works on the whole face. Each side has three choices.

This gives 6 × 24 × 3 × 3 = 1,296 tables. The checker verifies that all are distinct. The model family and the meaning of a question are supplied in advance.

Start with all valid names at the four corners of one parity. For example the even corners are 000, 011, 101 and 110. Each edge contains one observed corner, and each extended face contains two. Four, five and six appearances therefore correspond to zero, one and two extensions.

Group the tables by the four complete answers. For either parity, 24 distinct views leave six tables each, 288 leave two each, and 576 leave one each. The weighted count is 24 × 6 + 288 × 2 + 576 = 1,296.

For further questions a teacher can supply any single name valid at that corner. A set of questions distinguishes all remaining tables exactly when no two tables allow the same sequence of replies. The verifier enumerates these replies. With five appearances the only guaranteed single question is at the bitwise complement of the double answer’s corner. With four appearances no one question suffices and all six possible pairs of unseen corners work. With six appearances the table is already unique.

The illustrated view is (ac, b, d, c) in even-corner order. The two possible completions show why the choice matters.

| First switch | 001 | 010 | 100 | 111 |
| --- | --- | --- | --- | --- |
| 1 | a | bc | c | d |
| 2 | a | c | cd | b |

Only the last column has disjoint sets of answers. This stopping rule depends on the specified family and the initial access to **all** names at the observed corners.
