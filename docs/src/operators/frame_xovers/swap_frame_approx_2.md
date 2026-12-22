# swap_frame_approx_2

Crossover (`num_parents=2`), defined in `src/byron/operators/frame_xovers.py`.

## Overview

The `approx_2` variant of the swap of subtrees, which exchanges a frame, a bunch or a single macro between the two parents. It calls `_swap_frame` with its two parents and `limit_context=3`: the two roots must be of the same class, and their two nearest ancestors too. It returns the two offspring of `_swap_frame`, or none if it aborts; see the note of `_swap_frame` for what it does and when it fails.

## Pseudocode

```text
return _swap_frame(parent1, parent2, limit_context=3)   # (1, 2)
```

## Steps

1. Call `_swap_frame` with the two parents and `limit_context=3`. The operator takes no `strength`: `simple_ea` passes it only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of each offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring that are not valid, and records their lineage; a `ByronOperatorFailure` counts as an abort.
