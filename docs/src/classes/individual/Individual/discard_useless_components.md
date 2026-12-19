> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.discard_useless_components

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Prunes the genome: removes every node that the body of the individual (the first subtree of `NODE_ZERO`) does not reach, following `FRAMEWORK` and `LINK` edges forward. Reaching a node keeps the whole tree under `NODE_ZERO` that holds it, so a subroutine reached through a global reference to its first macro, or the tree of a frame parameter, survives, while a tree that nobody references any more is removed, together with isolated nodes. The genetic operator wrapper calls it on every offspring.

## Pseudocode

```text
T ← get_structure(G)                                                         # (1)
root ← {n: r | r child of NODE_ZERO in T, n in the subtree of r}             # (1)
R ← {NODE_ZERO};  S ← [first child of NODE_ZERO in G]                        # (2)
while S ≠ ∅:                                                                 # (3)
    N ← nodes of the subtree of S.pop() in T;  R ← R ∪ N                     # (3)
    S += sorted({root[v] | u ∈ N, edge u → v in G, v ∈ root} − R)            # (4)
remove from G every node not in R                                            # (5)
```

## Steps

1. Map every node of every tree hung from `NODE_ZERO` to the root of its tree.
2. Start from `NODE_ZERO` and the body, the subtree of the first edge out of `NODE_ZERO` in the genome.
3. Take a tree to visit and mark all the nodes of its subtree, along `FRAMEWORK` edges, as reached.
4. Follow every edge out of these nodes, `LINK` edges included, and queue the trees that hold their targets, in sorted order, unless they were already reached. Edges are followed forward only: a tree that references a reached one is not reached by that.
5. Remove every node that was not reached, with its edges, with `remove_nodes`, so that the shared values they own pass to other instances. Before 17-Dec-2026 the method kept every component weakly connected to the body, so a tree that nobody referenced survived if one of its own references pointed to a kept tree, e.g., an old tree of a frame parameter that referenced a tree shared with a live one, and was then dumped on its own.
