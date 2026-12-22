# _repair_references

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Gives a new target to every structural parameter of a genome that has no legal one, after a crossover spliced it. A reference may have lost its target (removed, or not copied), or point to a node that is no longer legal. Such references are mutated with strength 1, which picks a new legal target at random; a global reference may also create a new frame. The node tags are marked as stale first, since the structure changed.

Used by the crossovers between macro bunches of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through `_assemble`, by the crossovers of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_replace_subtree`, and by the frame parameters of `src/byron/framework/parameter_structural_global.py` (`_mutate_packed_tree`).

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
