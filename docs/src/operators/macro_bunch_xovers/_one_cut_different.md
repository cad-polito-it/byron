# _one_cut_different

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

One-cut crossover of two bunches, with a cut in each bunch. A cut `P1` in the first bunch and a cut `P2` in the second are drawn: the first offspring takes the macros of the first bunch before `P1`, then those of the second bunch from `P2` on; the second offspring takes the other macros. The cuts are drawn uniformly among those that give two bunches of legal size ([`_one_cuts`](_one_cuts.md)), except the two that just exchange the bunches. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair of bunches has a legal cut, if the offspring equal their parents, or if a reference cannot get a new target. Used by `macro_bunch_one_cut_different_*`.

## Pseudocode

```text
draw(n1, n2, size):                                                           # [1]
    (cut1, cut2) ← random choice of _one_cuts(n1, n2, size)                   # [1]
    plan1 ← parent1[:cut1] + parent2[cut2:]; plan2 ← parent2[:cut2] + parent1[cut1:]   # [2]
return _crossover(…, accept: some legal cut exists, draw)                     # [3]
```

## Implementation

```python
def _one_cut_different(parent1: Individual, parent2: Individual, *, limit_context: int | None) -> list[Individual]:
    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        # [step 1]
        cut1, cut2 = rrandom.choice(_one_cuts(n1, n2, size))
        # [step 2]
        return _join((0, 0, cut1), (1, cut2, n2)), _join((1, 0, cut2), (0, cut1, n1))

    # [step 3]
    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: bool(_one_cuts(n1, n2, size)), draw)
```
