> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _is_inner_frame

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Tells whether a node of a genome is a frame that `subtree_crossover` may replace: a frame that is neither `NODE_ZERO`, nor a bunch, nor the top frame of the individual (the child of `NODE_ZERO` whose type is `G.graph['top_frame']`). Replacing the top frame would just copy the other parent. The frames that global references create under `NODE_ZERO` are accepted.

Used by the genetic operator `subtree_crossover`, directly or through other helpers.

## Pseudocode

```text
s ← selement of node
if node = NODE_ZERO or s is not a FrameABC or s is a bunch: return false   # (1)
return not (predecessor of node = NODE_ZERO and type(s) is G.graph.top_frame)  # (2)
```

## Steps

1. Reject `NODE_ZERO`, macros, and bunches.
2. Reject the top frame: the child of `NODE_ZERO` of the type of the top frame.
