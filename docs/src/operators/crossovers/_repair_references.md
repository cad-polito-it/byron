> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _repair_references

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Gives a new target to every structural parameter of a genome that has no legal one, after a crossover spliced it. A reference may have lost its target (removed, or not copied), or point to a node that is no longer legal. Such references are mutated with strength 1, which picks a new legal target at random; a global reference may also create a new frame. The node tags are marked as stale first, since the structure changed.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
G.graph._providers ← {}                                                    # (1)
for each (node, p) of get_node_parameters(G), p structural:                # (2)
    if node is still in G and not _has_legal_target(p): p.mutate(1)       # (3)
```

## Steps

1. Forget which node tags were computed, so that they are computed again.
2. List the structural parameters of the genome.
3. Mutate each one without a legal target, skipping those whose node was removed by a global reference that pruned a detached component. A reference with no legal target raises `ByronOperatorFailure`.
