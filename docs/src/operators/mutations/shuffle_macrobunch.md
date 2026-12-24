# shuffle_macrobunch

Mutation.

| | |
| --- | --- |
| Source | `operators/mutations.py` |
| Code last changed | `c9cb92a`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: abort no-op offspring and count outcomes per call) |
| Page written | 2026-12-24 |


## Overview

Mutation (`num_parents=1`): swaps macros inside a randomly chosen bunch of a clone of the parent. The bunch is chosen among the [`MacroBunch`](../../classes/frame/MacroBunch.md) nodes with at least two macros. [`_swap_random_pairs`](_swap_random_pairs.md) swaps two distinct macros, then more pairs while the order equals the original one or while fewer than `len(bunch) − 1` swaps were done and a random draw is below `strength`. Only the order changes: macros, parameters and references stay as they are. If a local reference ends up outside its allowed targets (e.g., a backward-only jump now pointing forward), the operator aborts. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no bunch has two macros or the new order breaks a local reference.

## Pseudocode

```text
offspring ← clone of parent                                       # [1]
candidates ← macro bunches with ≥ 2 children; if none: fail      # [2]
node ← random candidate                                           # [3]
macros ← _swap_random_pairs(successors of node, strength)         # [4]
set the order of the successors of node to macros                 # [4]
if a local reference of macros is broken: fail                    # [5]
return [offspring]                                                # [6]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def shuffle_macrobunch(parent, strength=1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = list(select_nodes(G, element=MacroBunch, min_children=2, order='genome'))
    if not candidates:
        raise ByronOperatorFailure
    # [step 3]
    node = rrandom.choice(candidates)
    # [step 4]
    macros = _swap_random_pairs(get_successors(NodeReference(G, node)), strength)
    set_successors_order(NodeReference(G, node), macros)
    # [step 5]
    if _has_broken_local_references(G, macros):
        raise ByronOperatorFailure
    # [step 6]
    return [offspring]
```
