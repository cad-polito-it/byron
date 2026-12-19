> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _recursive_unroll

Private function, defined in `src/byron/operators/graph_tools.py`.

## Overview

Dispatches the unrolling of a syntactic element: frames go to `_unroll_frame`, macros to `_unroll_macro`. It accepts the name of an element as well, which it resolves through `SE_DIRECTORY`. It returns the root node of the new subtree. `depths` counts, for each frame with a `DEPTH_LIMIT` (a `bnf` rule), how many instances of it enclose `top`: unrolling a frame nested in itself more than its limit fails with `ByronOperatorFailure`, so a recursive rule never overflows the Python stack. Before 17-Dec-2026 there was no limit (known bug H1).

Used by the genetic operators `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
if top is a str: top ← first element of SE_DIRECTORY equal to top  # (1)
depths ← copy of depths (empty if None)                              # (2)
if top has a DEPTH_LIMIT:                                            # (2)
    depths[top] ← depths[top] + 1                                    # (2)
    if depths[top] > top.DEPTH_LIMIT: fail                           # (2)
if top is a frame type: n ← _unroll_frame(top, G, depths)            # (3)
else if top is a macro type: n ← _unroll_macro(top, G)               # (3)
else: raise NotImplementedError                                      # (3)
return n                                                             # (4)
```

`fail` raises `ByronOperatorFailure`.

## Steps

1. If `top` is a string, replace it with the element of `SE_DIRECTORY` that compares equal to it. The lookup is a linear scan; if no element matches, `StopIteration` is raised.
2. Copy the counts, so that siblings do not see each other's: each path from the root has its own. If `top` has a `DEPTH_LIMIT` that is not `None`, count it, and fail if it is now nested more times than its limit. The nodes already added stay in the graph, detached: `random_individual` retries with a new individual, and the operators that unroll new targets abort, so the partial genome is dropped.
3. Unroll a `FrameABC` subclass with `_unroll_frame`, passing the counts down, a `Macro` subclass with `_unroll_macro`; anything else raises `NotImplementedError`.
4. Return the root node of the new subtree.
