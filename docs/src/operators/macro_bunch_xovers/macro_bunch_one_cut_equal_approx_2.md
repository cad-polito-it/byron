# macro_bunch_one_cut_equal_approx_2

Crossover (`num_parents=2`), defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

The `approx_2` variant of the one-cut crossover of bunches of the same size between macro bunches, which cuts two bunches of the same size at the same point, and exchanges their tails. It calls `_one_cut_equal` with all its arguments, `strength` included, but with `limit_context=3`: the two bunches must be of the same class, and their two nearest ancestors must be of the same classes. It returns the two offspring of `_one_cut_equal`, or none if it aborts; see the note of `_one_cut_equal` for what it does and when it fails.

## Pseudocode

```text
return _one_cut_equal(parent1, parent2, *args, strength=strength,         # (1, 2)
            **kwargs, limit_context=3)                                    # (1)
```

## Steps

1. Pass every argument to `_one_cut_equal`, overriding any `limit_context` given by the caller with `3`. `strength` is an explicit keyword, 1.0 by default, because `simple_ea` passes the strength only to the operators whose signature names it.
2. Return its result. The `@genetic_operator` wrapper then removes the components of each offspring that are no longer reachable, sorts the children of every node by `_order`, drops the offspring that are not valid, and records their lineage; a `ByronOperatorFailure` counts as an abort.
