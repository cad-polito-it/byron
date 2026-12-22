# swap_frame_any

Crossover (`num_parents=2`), defined in `src/byron/operators/frame_xovers.py`.

## Overview

The `any` variant of the swap of subtrees, which exchanges a frame, a bunch or a single macro between the two parents. It calls `_swap_frame` with all its arguments, `strength` included, but with `limit_context=1`: the two roots must only be of the same class. It returns the two offspring of `_swap_frame`, or none if it aborts; see the note of `_swap_frame` for what it does and when it fails.

## Pseudocode

```text
return _swap_frame(parent1, parent2, *args, strength=strength,            # (1, 2)
            **kwargs, limit_context=1)                                    # (1)
```

## Steps

1. Pass every argument to `_swap_frame`, overriding any `limit_context` given by the caller with `1`. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it; `_swap_frame` ignores it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of each offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring that are not valid, and records their lineage; a `ByronOperatorFailure` counts as an abort.
