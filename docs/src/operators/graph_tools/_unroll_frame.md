> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _unroll_frame

Private function, defined in `src/byron/operators/graph_tools.py`.

## Overview

Adds a `FRAME` node for a frame type and recursively unrolls its successors below it, passing on `depths`, the counts of the enclosing frames that have a `DEPTH_LIMIT` (see `_recursive_unrol`). The successors are decided by the frame instance: a sequence yields its fixed elements, an alternative one random element, and a bunch a random number of random elements from its pool.

Used by the genetic operators `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
n ← Node();  add n to G                                 # (1)
f ← frame_class()                                       # (2)
G.nodes[n] ← {_type: FRAME, _selement: f}               # (2)
for s in f.successors:                                  # (3)
    c ← _recursive_unrol(s, G, depths)                 # (3)
    add FRAMEWORK edge n → c                            # (3)
return n                                                # (4)
```

## Steps

1. Create a new node with a fresh id and add it to the graph.
2. Instantiate the frame class, and store `_type = FRAME` and the instance as `_selement` in the node.
3. For each successor of the instance, in order, unroll it recursively and link its root to the new node with a `FRAMEWORK` edge. `successors` is computed once, so the random choices of alternatives and bunches are drawn here.
4. Return the new node.
