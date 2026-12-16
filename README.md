# Geometric computation

[**Interactive site**](https://polylabs-research.net/geometric-computation) · [**Quantum results**](https://polylabs-research.net/geometric-computation#quantum) · [Methods and proofs](METHODS.md) · [Run the checks](#reproduce-the-results) · [PolyLabs Research](https://polylabs-research.net/)

Can you tell whether a walk visits all **400 sites** in a single cycle by looking at just **two switches**?

[![Two triangular arrays of 400 sites. Changing y from zero to one joins three cycles of lengths 213, 117 and 70 into one cycle of length 400.](figures/cycles.svg)](METHODS.md#the-400-sites)

Each mark is a site. Marks with the same shape belong to the same cycle. The walk on the left returns to its starting point before visiting the other two groups. On the right, changing one switch joins all three.

This is a collection of finite experiments from PolyLabs Research. We study how a system can choose its next observation, retain a result and recognise when it has enough evidence. The examples are separate constructions. The research is ongoing.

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

Choose a switch position at random and compare two corners. The probability that they agree matches a qubit test for the eight directions on the cube. To model repeatable binary measurements, we also need a fresh position for each test and a rule for updating all three switches.

[![Six shared records match a singlet on the cube. Mixing the four corners of a face gives a CHSH score of 2. A sharp measurement requires 2.488034.](figures/quantum.svg)](QUANTUM.md#the-bell-boundary)

Two classical readers can reproduce the singlet probabilities for **36 pairs of settings** by sharing a position and opposite signs. One extra sharp measurement puts the singlet prediction beyond the reach of that model. The predicted CHSH score is **2.488034**, above the local bound of 2. These are calculations of ideal probabilities. No physical qubits were used.

[Read the argument and its limits](QUANTUM.md) · [Download the quantum examples](https://github.com/PolyLabs-research/geometric-computation/releases/download/v0.2.0/quantum.html) · [Check the counts and amplitudes](quantum.py)

## Reproduce the results

Download [the original examples](https://github.com/PolyLabs-research/geometric-computation/releases/download/v0.2.0/explore.html) or [the quantum comparisons](https://github.com/PolyLabs-research/geometric-computation/releases/download/v0.2.0/quantum.html) and open the file in a browser. Both work offline. To check the experiments and redraw all five figures, use Python 3.10 or later. The scripts use only the standard library.

```sh
python3 check.py
python3 quantum.py
python3 figures.py
python3 quantum_figure.py
```

[Walks and exchanges](walks.py) · [Learning and cube models](inference.py) · [Verification](check.py) · [Figure generator](figures.py)

For the earlier geometry behind the exchange rule, see [the illustrated PolyLabs note](https://polylabs-research.net/prime-geometry) and its [companion repository](https://github.com/PolyLabs-research/prime-geometry).
