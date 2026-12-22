# _clone_ids

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Maps the nodes of a genome to those of its clone. `Individual.clone` gives every node a new id, but keeps the order of the nodes (`Node.reset_labels`), so the nodes correspond by position. In paranoia mode it checks that the two genomes have the same number of nodes, and that the corresponding nodes hold elements of the same class. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_crossover` and `_swap_frame`.

## Pseudocode

```text
assert |G| = |clone| and the classes of the elements match    # (1)
return dict(zip(G.nodes, clone.nodes))                        # (2)
```

## Steps

1. Check that the clone matches the genome, in paranoia mode only; the check fails if the clone was changed.
2. Pair the nodes by position.
