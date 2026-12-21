# _is_inner_frame

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Tells whether the frame of a `NodeView` is one that `subtree_crossover` may replace: a frame that is neither a bunch nor the top frame of the individual (the child of `NODE_ZERO` whose type is `G.graph['top_frame']`). Replacing the top frame would just copy the other parent. The frames that global references create under `NODE_ZERO` are accepted. It is the `where` predicate of `select_nodes`, which has already kept the frames (`element=FrameABC`) and skipped `NODE_ZERO`.

Used by the genetic operator `subtree_crossover`, directly or through other helpers.

## Pseudocode

```text
if view.selement is a MacroBunch or a FrameBunch: return false                    # (1)
return not (predecessor of view = NODE_ZERO and view.type_ is G.graph.top_frame)  # (2)
```

## Steps

1. Reject the bunches, of macros or of frames.
2. Reject the top frame: the child of `NODE_ZERO` of the type of the top frame.
