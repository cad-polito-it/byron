# _nodes_by_type

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Maps the type of each node of a genome selected by `select_nodes` with the given filters (the bunches, `element=(MacroBunch, FrameBunch)`, or the inner frames, `element=FrameABC, where=_is_inner_frame`) to the list of its nodes. The nodes are taken in the order of `G.nodes`, and types appear in the order of the nodes, never in the order of a set: classes hash by their ids, strings whose hashes Python randomizes in each process, so the order of a set of classes would differ between processes, and seeded runs would not be reproducible.

Used by the genetic operators `bunch_onepoint_crossover` and `subtree_crossover`, directly or through other helpers.

## Pseudocode

```text
nodes ← {}                                                                 # (1)
for n ∈ select_nodes(G, order='genome', **filters):                       # (2)
    append n to nodes[type of n's selement]                               # (2)
return nodes                                                               # (3)
```

## Steps

1. Start with an empty dictionary, which keeps the insertion order.
2. Add each selected node, in the order of `G.nodes`, to the list of its type; `NODE_ZERO` is never selected.
3. Return the dictionary.
