# macro_bunch_one_cut_equal_exact

Crossover (`num_parents=2`), defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

The `exact` variant of the one-cut crossover of bunches of the same size between macro bunches, which cuts two bunches of the same size at the same point, and exchanges their tails. It calls `_one_cut_equal` with its two parents and `limit_context=None`: the two bunches must have the same whole TypePath, from `MacroZero` down to the bunch. It returns the two offspring of `_one_cut_equal`, or none if it aborts; see the note of `_one_cut_equal` for what it does and when it fails.

## Pseudocode

```text
return _one_cut_equal(parent1, parent2, limit_context=None)   # (1, 2)
```

## Steps

1. Call `_one_cut_equal` with the two parents and `limit_context=None`. The operator takes no `strength`: `simple_ea` passes it only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of each offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring that are not valid, and records their lineage; a `ByronOperatorFailure` counts as an abort.
