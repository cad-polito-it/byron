# _two_cut

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Two-cut crossover of two bunches: the middle segments are exchanged. Two cuts `P11 < P12` in the first bunch and `P21 < P22` in the second are drawn: the first offspring takes the macros of the first bunch before `P11`, those of the second bunch from `P21` to `P22`, and those of the first from `P12` on; the second offspring takes the macros of the second bunch before `P21`, those of the first from `P11` to `P12`, and those of the second from `P22` on. The cuts are drawn uniformly among those that give two bunches of legal size, except those that just exchange the bunches: first the lengths of the segments, weighted by the number of ways to place them ([`_two_cut_lengths`](_two_cut_lengths.md)), then the places. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair of bunches has a legal cut, if the offspring equal their parents, or if a reference cannot get a new target. Used by `macro_bunch_two_cut_*`.

## Pseudocode

```text
lengths ← _two_cut_lengths(n1, n2, size); total ← Σ weights              # [1]
k ← random int in [0, total); walk the weights → (length1, length2)      # [2]
start1 ← random in [0, n1 − length1]; start2 ← random in [0, n2 − length2]   # [3]
plan1 ← parent1[:start1] + parent2[start2:end2] + parent1[end1:]         # [4]
plan2 ← parent2[:start2] + parent1[start1:end1] + parent2[end2:]         # [4]
return _crossover(…, accept: some legal cut exists, draw)                # [5]
```

## Implementation

```python
def _two_cut(parent1: Individual, parent2: Individual, *, limit_context: int | None) -> list[Individual]:
    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        # [step 1]
        lengths = _two_cut_lengths(n1, n2, size)
        total = sum(w for _, _, w in lengths)
        # [step 2]
        k = rrandom.random_int(0, total)
        for length1, length2, weight in lengths:
            if k < weight:
                break
            k -= weight
        # [step 3]
        start1 = rrandom.random_int(0, n1 - length1 + 1)
        start2 = rrandom.random_int(0, n2 - length2 + 1)
        end1, end2 = start1 + length1, start2 + length2
        # [step 4]
        plan1 = _join((0, 0, start1), (1, start2, end2), (0, end1, n1))
        plan2 = _join((1, 0, start2), (0, start1, end1), (1, end2, n2))
        return plan1, plan2

    # [step 5]
    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: bool(_two_cut_lengths(n1, n2, size)), draw)
```
