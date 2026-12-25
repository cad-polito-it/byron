# _crossover

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 14:21:31 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Runs a crossover between two bunches: the steps they all share. It picks a pair of compatible bunches whose sizes `accept` takes ([`_choose_pair`](_choose_pair.md)), asks `draw` for the plans of the two new bunches (each a list of `(parent, index)`: the `index`-th child of the bunch of that parent), and builds the two offspring, each a clone of one parent whose bunch is assembled from its plan ([`_assemble`](_assemble.md)). Both callables get the numbers of macros of the two bunches and their legal range of sizes ([`_size`](_size.md)). Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair is compatible, if `draw` fails, or if a reference cannot get a new target. There is no check that the offspring differ from their parents: the wrapper drops any that equals a parent (22-dec-2026).

## Pseudocode

```text
assert limit_context is ∅ or ≥ 0                                         # [1]
bunches ← _choose_pair(G1, G2, limit_context, accept)                    # [2]
children ← the children of each chosen bunch                             # [3]
plans ← draw(n1, n2, size of the first bunch)                            # [4]
offsets ← local reference offsets of each parent's children              # [5]
offspring ← [clone of parent1, clone of parent2]                         # [6]
for receiver in (0, 1): map the nodes to the clone; _assemble(...)       # [7]
return offspring                                                         # [8]
```

## Implementation

```python
def _crossover(parent1, parent2, limit_context, accept, draw) -> list[Individual]:
    # [step 1]
    assert limit_context is None or limit_context >= 0, ...
    genomes = parent1.genome, parent2.genome
    # [step 2]
    bunches = _choose_pair(*genomes, limit_context, accept)
    # [step 3]
    children = _children(genomes[0], bunches[0]), _children(genomes[1], bunches[1])
    # [step 4]
    plans = draw(len(children[0]), len(children[1]), _size(genomes[0], bunches[0]))
    # [step 5]
    offsets = _local_offsets(genomes[0], children[0]), _local_offsets(genomes[1], children[1])
    # [step 6]
    offspring = [parent1.clone, parent2.clone]
    # [step 7]
    for receiver in (0, 1):
        # a clone has new node ids, in the same order (see `_clone_ids`)
        G = offspring[receiver].genome
        clone_id = _clone_ids(genomes[receiver], G)
        bunch = clone_id[bunches[receiver]]
        own = [clone_id[c] for c in children[receiver]]
        donor = 1 - receiver
        _assemble(G, bunch, own, genomes[donor], children[donor], receiver, plans[receiver], offsets)
    # NOTE[GX]: no check that the offspring differ from their parents: the wrapper drops any
    # offspring equal to a parent (22-dec-2026)
    # [step 8]
    return offspring
```
