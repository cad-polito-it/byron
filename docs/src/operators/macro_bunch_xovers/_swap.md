# _swap

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Swaps macros between two compatible bunches, each with the macro in the same position of the other: the offspring keep the sizes of their parents' bunches. A position that both bunches have is drawn and swapped; then, while a random draw is below `strength`, another position, never one already swapped, is swapped too, until none is left. Aborts if the parents have no compatible pair of non-empty bunches, or if a reference cannot get a new target; an offspring equal to one of the parents is dropped by the `@genetic_operator` wrapper, which aborts the call if none is left. Used by the genetic operators `macro_bunch_swap_exact`, `_approx_1`, `_approx_2` and `_any`, which set `limit_context`.

## Pseudocode

`fail` raises `ByronOperatorFailure`; the plans list the macros of each new bunch as `(parent, index)`.

```text
accept(n1, n2) ← n1 > 0 and n2 > 0                                  # (1)
draw(n1, n2):                                                       # (2)
    plan1 ← [(0, i) for i < n1];  plan2 ← [(1, i) for i < n2]       # (2)
    positions ← [0, …, min(n1, n2) − 1]                             # (2)
    repeat:                                                         # (3)
        i ← pop a random item of positions                          # (3)
        swap plan1[i] and plan2[i]                                  # (3)
    until positions = ∅ or random_float(0, 1) ≥ strength            # (4)
    return plan1, plan2                                             # (4)
return _crossover(parent1, parent2, limit_context, accept, draw)    # (5)
```

## Steps

1. Accept only pairs of non-empty bunches.
2. Start from the plans of the two bunches as they are.
3. Draw a position, remove it from the candidates, and swap the two macros in it: the first offspring takes the macro of the second bunch, and vice versa.
4. Swap another position while a random draw is below `strength`, and while some position is left. With `strength` 0, exactly one position is swapped; with `strength` 1, all of them.
5. Let `_crossover` choose the pair, build the two offspring, and check that they differ from the parents.
