> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _copy_subtrees

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Copies some subtrees of a donor genome `G2` into a genome `G1`, and returns their new roots, not linked to any node. New nodes are created in preorder, and the children of each node are linked in the order of the donor, which is the order of the phenotype. Each node gets a new instance of its selement, its `_type`, and deep copies of its plain parameters. Structural parameters are rebuilt as new instances (a deep copy would also copy the donor genome they are fastened to), fastened to the new nodes, and pointed to the copy of their target if it was copied too; otherwise they are left unset, for `_repair_references`. Derived tags, such as `_path`, are not copied: they are recomputed when needed.

With `copy_packed`, the default, a frame parameter of the copy takes its packed tree along: the tree is copied too, recursively, hung from `NODE_ZERO` of `G1`, and the parameter points to it. Each tree is copied once, and `copies` maps the donor roots to their copies, so frame parameters that share a tree in `G2` share its copy in `G1`, also over several calls, as in `_give_parameters`. `_copy_packed_tree`, which copies a tree inside its own genome, turns it off, since there the copy shares the nested trees of the original. Before 18-Dec-2026 every frame parameter of a copied macro was left unset and got a new random tree, so a crossover threw away the expressions, conditions and blocks of the donor (known bug M19).

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
old ← the nodes of the subtrees of roots in G2, in preorder               # (1)
mapping ← {n: Node() for n in old}                                         # (1)
for each n in old:                                                         # (2)
    add mapping[n] to G1                                                  # (2)
    for each (key, value) of n:                                           # (3)
        _selement → new instance;  structural → new instance, remember    # (3)
        shared → new instance bound to G1, owner takes the donor's value  # (3)
        _type or plain parameter → deep copy;  anything else → skip       # (3)
for each n in old, for each child c of n:                                  # (4)
    add a FRAMEWORK edge mapping[n] → mapping[c]                          # (4)
for each rebuilt reference (node, p, old target):                          # (5)
    p.fasten(node);  if old target in mapping: p.value ← mapping[target]  # (5)
if copy_packed:                                                            # (6)
    for each rebuilt frame parameter p whose target t was not copied:     # (6)
        if t not in copies:                                               # (6)
            copies[t] ← _copy_subtrees(G2, [t], G1, copies=copies)        # (6)
            add a FRAMEWORK edge NODE_ZERO → copies[t]                    # (6)
        p.value ← copies[t]                                               # (6)
return [mapping[r] for r in roots]                                         # (7)
```

## Steps

1. List the nodes to copy, and give each a new id, in preorder.
2. Create the new nodes.
3. Copy the attributes: a new selement instance, deep copies of `_type` and of the plain parameters, and new instances of the structural parameters, remembering their old targets. A shared parameter becomes a new instance bound to `G1`, so it shares the value of its class in `G1`; if `G1` has none yet, the new instance owns it and takes the donor's value (known bug H3, fixed on 17-Dec-2026).
4. Copy the `FRAMEWORK` edges between copied nodes, with key 0, node by node in the order of the children (`_children`), so that the copy keeps the order of the phenotype.
5. Fasten the rebuilt references to their nodes, and keep the targets that were copied.
6. With `copy_packed`, copy the packed tree of each frame parameter whose target was not among the copied nodes, unless `copies` already holds it, hang it from `NODE_ZERO`, and point the parameter to it. The recursion copies the trees nested in it; it ends, since a packed tree never reaches its own frame parameter.
7. Return the new roots.
