# Geometric computation

[**Interactive site**](https://polylabs-research.net/geometric-computation) · [Quantum Geometry](https://polylabs-research.net/quantum-geometry) · [Methods and proofs](METHODS.md) · [Run the checks](#reproduce-the-results) · [PolyLabs Research](https://polylabs-research.net/)

Can you tell whether a walk visits all **400 sites** in a single cycle by looking at just **two switches**?

Yes, in both families of walks studied here. **The first switch tells you which other switch matters.** With equally likely inputs, that saves **20%** of the reads in one experiment and **33⅓%** in the other, compared with the best fixed order allowed to stop early. An ordinary decision tree matches both results.

[Try changing a switch](https://polylabs-research.net/geometric-computation#cycles) · [See when fewer reads cost more](#when-do-fewer-reads-cost-more) · [Check the limits of the rule](METHODS.md#an-indistinguishable-pair)

[![Two triangular arrays of 400 sites. Changing y from zero to one joins three cycles of lengths 213, 117 and 70 into one cycle of length 400.](figures/cycles.svg)](METHODS.md#the-400-sites)

Each mark is a site. Marks with the same shape belong to the same cycle. The walk on the left returns to its starting point before visiting the other two groups. On the right, changing one switch joins all three.

We can check **every switch combination** by tracing the cycles on all 400 sites. That gives us a way to test whether a learner can recover the rule from incomplete examples. Two separate experiments show how to [retain a comparison](#can-we-reuse-a-comparison) and [recognise when to stop asking](#when-can-we-stop-asking).

## Which switch should we read?

In the first experiment there are three switches, `s`, `x` and `y`. Reading `s` tells us nothing on its own about whether there is one cycle. It tells us **where to look next**. If `s = 0`, read `x`. If `s = 1`, read `y`. A value of 1 means there is one cycle.

A second experiment gives `s` three values. On the new branch, the answer is the complement of `z`.

[![Decision tree for s equal to 0, 1 or 2 returning x, y or one minus z. Adaptive reading takes two observations in both experiments. The best fixed orders average 2.5 and 3.](figures/reading.svg)](METHODS.md#choosing-the-next-observation)

We gave a learner labelled examples and the assumption that two readings suffice. We hid one example, fitted a rule from the others, then repeated with each example hidden in turn.

| Experiment | Held-out answers correct | Best fixed order, mean reads | Adaptive reads |
| --- | ---: | ---: | ---: |
| Two branches | 8 of 8 | 2.5 | 2 |
| Three branches | 24 of 24 | 3 | 2 |

All inputs have equal weight. Even a fixed order can stop as soon as the answer is certain. These figures count observations. They say nothing about elapsed time or the cost of training.

**Where the rule breaks.** Reverse one part of the second construction while keeping the visible switches unchanged. The same rule gets just **14 of 24** answers right. [See two walks with identical readings and opposite answers.](METHODS.md#an-indistinguishable-pair)

## When do fewer reads cost more?

Imagine a device with two local readings, `x` and `y`. A remote lookup, `s`, tells you which one to use. If the two readings agree, you can skip the lookup. How expensive would the lookup have to be for it to make sense to read both local values first?

Give each local read a cost of one unit. With equally likely inputs, the two strategies tie when the lookup costs **two units**. Above that, reading both local values first is cheaper on average.

Try the same question with three branches. From a checkout of `main`, run the following commands with Python 3.10 or later.

```sh
python3 costs.py
python3 costs.py --costs 10 1 1 1
```

| Cost per read in order `s x y z` | Best fixed order | Fitted two-read rule | Best decision tree |
| --- | ---: | ---: | ---: |
| `1 1 1 1` | 36,000 | 24,000 | 24,000 |
| `10 1 1 1` | 126,000 | 132,000 | 122,000 |

These are expected observation costs for **12,000 decisions** with the same 24 equally likely inputs. All three strategies return the correct answer on every input. The last column allows the next question to depend on every answer so far. The calculator uses the complete table to find the cheapest such tree. It excludes training, computation and network latency.

[Work through the 122,000-unit result](METHODS.md#pricing-the-observations) or run `python3 costs.py --help` to change the costs, branch count or number of decisions.

## Can we reuse a comparison?

Compare two bits once. If they differ, pass the next number through. If they agree, output zero. The setting is stored in the counts of pieces at three positions. Each read changes those counts and restores them four steps later.

[![Two sequences of five stacked bars. For input three the block setting emits 4, 11, 0, 0 and the pass setting emits 1, 7, 3, 4. In both sequences the last bar matches the first.](figures/memory.svg)](METHODS.md#retaining-a-comparison)

The **third** emission gives the answer. The **fourth** records the setting. Try an input of zero in the explorer. Both answers are zero, yet the fourth emission still distinguishes pass from block.

## When can we stop asking?

Imagine that each corner of a cube accepts one or two names. A name might stand for a valid response to a question. At the four corners with an even number of ones, we see **every** valid name. For the remaining corners we can ask for just one name at a time.

[![The even corners of a cube form a tetrahedron. With names ac, b, d and c, a question at 111, opposite 000, distinguishes the last two possible models.](figures/opposite.svg)](METHODS.md#knowing-when-to-stop)

In the illustrated case two models fit. Only **111** guarantees a decisive reply. A reply of `d` means read switch 1 first. A reply of `b` means read switch 2 first.

Across the [defined family of 1,296 models](METHODS.md#knowing-when-to-stop), counting all appearances of names, including repeats, gives a stopping rule.

| Appearances at the four corners | Models left | What to do |
| ---: | ---: | --- |
| 6 | 1 | Stop. |
| 5 | 2 | Ask opposite the corner with two names. |
| 4 | 6 | Ask at any two distinct unseen corners. |

## How far can three switches imitate a qubit?

This research now has its own home in [**Quantum Geometry**](https://github.com/PolyLabs-research/quantum-geometry). [Try the interactive diagrams](https://polylabs-research.net/quantum-geometry) or [read the argument](https://github.com/PolyLabs-research/quantum-geometry/blob/main/QUANTUM.md). The original [v0.2.0 comparison](QUANTUM.md) remains available for reproducibility.

## Reproduce the results

Download [the three interactive examples from v0.2.0](https://github.com/PolyLabs-research/geometric-computation/releases/download/v0.2.0/explore.html) and open the file in a browser. It works offline. To check the current experiments and redraw their four figures, use Python 3.10 or later from the repository root. The scripts use only the standard library.

```sh
python3 check.py
python3 figures.py
```

[Walks and exchanges](walks.py) · [Learning and cube models](inference.py) · [Observation costs](costs.py) · [Verification](check.py) · [Figure generator](figures.py)

For the earlier geometry behind the exchange rule, see [the illustrated PolyLabs note](https://polylabs-research.net/prime-geometry) and its [companion repository](https://github.com/PolyLabs-research/prime-geometry).
