# _is_candidate

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

Tells whether the subtree of a node may be swapped by `_swap_frame`. Every node may, except node zero, which `select_nodes` skips anyway; the root of the body, the tree of the top frame hung from node zero, since swapping it would only exchange the two parents; and the macros without parameters, which are identical to any other macro of their class. Procedures and packed trees hung from node zero stay eligible. Used by the genetic operators `swap_frame_*`, through `_choose_pair`.

## Pseudocode

```text
e ← the selement of node                                                # (1)
if e is a Macro and node has no ParameterABC: return False              # (1)
is_body ← predecessor(node) = NODE_ZERO and type(e) is the top frame    # (2)
return node ≠ NODE_ZERO and not is_body                                 # (3)
```

## Steps

1. Reject a macro without any parameter.
2. Recognize the root of the body: a child of node zero whose element is of the class of the top frame, `G.graph['top_frame']`.
3. Accept any other node but node zero.
