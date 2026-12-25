# _swap_frame

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/frame_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/frame_xovers.py) |
| **Code time** | 22-Dec-2026 16:26:12 |
| **Commit** | [`7778310`](https://github.com/cad-polito-it/byron/commit/7778310f9b775f16ec53fe198f03a1da299954b1) *feat(operators)!: drop the unused strength argument from crossovers* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Swaps two subtrees with the same context between two individuals. A node of each parent is drawn among the pairs with the same context ([`_choose_pair`](_choose_pair.md)): a frame, a bunch or a macro with parameters, never `NODE_ZERO` nor the root of the body. Each offspring is a clone of a parent in which the subtree of the node is replaced, in the same position, by a copy of the subtree of the other node ([`_replace_subtree`](_replace_subtree.md)). The *context* is the last `limit_context` classes of the TypePath (the ClassPath): 1 is the class of the node only, 2 adds the frame above it, 3 the two frames above, and `None` or 0 the whole TypePath. As the TypePath ends with the class of the node, the two nodes are always of the same class, so a bunch is never swapped with a bunch of another class, whose `POOL` and `SIZE` might differ. Swapping two macros exchanges their parameters, so the references to a macro reach the content of the other.

The references follow the subtree. Those inside it keep their targets; a local reference of its root keeps the offset of its target among the siblings; a global reference whose target is in a tree hung from `NODE_ZERO` other than the body (a procedure) takes a copy of that tree, and a frame parameter a copy of its packed tree. A reference from outside into the old subtree reaches the node in the same position of the new one, if it is of the same class. Any other reference, and any without a legal target afterward, gets a new one. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair is compatible or a reference cannot get a target. There is no check that the subtrees differ: the wrapper drops an offspring equal to a parent (22-dec-2026).

## Pseudocode

```text
assert limit_context is ∅ or ≥ 0                                    # [1]
nodes ← _choose_pair(G1, G2, limit_context)                         # [2]
offsets ← _root_offsets(G_i, node_i) for both                       # [3]
offspring ← [clone of parent1, clone of parent2]                    # [4]
for receiver in (0, 1):                                             # [5]
    node ← the clone's id of nodes[receiver]                        # [5]
    _replace_subtree(G, node, donor genome, donor node, donor offsets)   # [6]
return offspring                                                    # [7]
```

## Implementation

```python
def _swap_frame(parent1, parent2, *, limit_context) -> list[Individual]:
    # [step 1]
    assert limit_context is None or limit_context >= 0, ...
    genomes = parent1.genome, parent2.genome
    # [step 2]
    nodes = _choose_pair(*genomes, limit_context)
    # [step 3]
    offsets = _root_offsets(genomes[0], nodes[0]), _root_offsets(genomes[1], nodes[1])
    # [step 4]
    # NOTE[GX]: no check that the two subtrees differ: the wrapper drops any
    # offspring equal to a parent (22-dec-2026)
    offspring = [parent1.clone, parent2.clone]
    for receiver in (0, 1):
        # [step 5]
        # a clone has new node ids, in the same order (see `_clone_ids`)
        G = offspring[receiver].genome
        node = _clone_ids(genomes[receiver], G)[nodes[receiver]]
        donor = 1 - receiver
        # [step 6]
        _replace_subtree(G, node, genomes[donor], nodes[donor], offsets[donor])
    # [step 7]
    return offspring
```
