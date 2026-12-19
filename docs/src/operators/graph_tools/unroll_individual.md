> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# unroll_individual

Function decorated with `@monitor.failure_rate`, defined in `src/byron/operators/graph_tools.py`.

## Overview

Expands a frame type into a new random subtree of an individual's genome, makes it the body of the individual by hanging it from `NODE_ZERO`, and gives a random value to every parameter of the subtree. It is the core of `random_individual`. It returns the root node of the new subtree, or `None` when the unroll produced nothing or the individual is not valid.

Used by the genetic operator `random_individual`, directly or through other helpers.

## Pseudocode

```text
assert individual is an Individual, top is a frame or macro type  # (1)
assert individual is not finalized                                # (1)
G ← individual.genome                                             # (2)
r ← unroll_selement(top, G)                                       # (2)
if r is undefined: return None                                    # (3)
add FRAMEWORK edge NODE_ZERO → r.node                             # (4)
initialize_subtree(r)                                             # (5)
if individual is valid: return r.node                             # (6)
return None                                                       # (6)
```

## Steps

1. In paranoia mode, check that `individual` is an `Individual`, that `top` is a subclass of `FrameABC` or `Macro`, and that the individual is not finalized, i.e., it has no fitness yet.
2. Unroll `top` into a detached subtree of the genome with `unroll_selement`, which also fastens the structural parameters of the new nodes.
3. If nothing was unrolled, return `None`.
4. Link the root of the new subtree to `NODE_ZERO` with a `FRAMEWORK` edge.
5. Initialize every parameter of the subtree with `initialize_subtree`, i.e., `mutate(1)` on each.
6. Return the root node if the individual is valid, `None` otherwise. The new subtree is left in the genome in both cases.
7. On the way out, `monitor.failure_rate` counts the call as a failure if the result is `None`, `0` or a `ByronOperatorFailure` was raised, and emits a `performance_warning` when more than 90% of 100, 1,000, ... calls failed. A recursive `bnf` deeper than its `depth_limit` fails with `ByronOperatorFailure`, which is counted too (before 17-Dec-2026 it could overflow the stack, known bug H1).
