# macro_bunch_two_cut_approx_2

Crossover (`num_parents=2`), defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

The `approx_2` variant of the two-cut crossover between macro bunches, which exchanges a middle segment of each bunch. It calls `_two_cut` with its two parents and `limit_context=3`: the two bunches must be of the same class, and their two nearest ancestors must be of the same classes. It returns the two offspring of `_two_cut`, or none if it aborts; see the note of `_two_cut` for what it does and when it fails.

## Pseudocode

```text
return _two_cut(parent1, parent2, limit_context=3)   # (1, 2)
```

## Steps

1. Call `_two_cut` with the two parents and `limit_context=3`. The operator takes no `strength`: `simple_ea` passes it only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of each offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring that are not valid, and records their lineage; a `ByronOperatorFailure` counts as an abort.
