# add_macro_to_bunch

Mutation.

| | |
| --- | --- |
| Source | `operators/mutations.py` |
| Code last changed | `f79aede`, 2026-12-22, version 0.8a2.dev0 (feat(sys)!: rename log_operators to operators_log and polish reports) |
| Page written | 2026-12-24 |


## Overview

Mutation (`num_parents=1`): adds a random macro to a randomly chosen bunch of a clone of the parent. The bunch is chosen among the [`MacroBunch`](../../classes/frame/MacroBunch.md) nodes that can still grow; the macro type is drawn from the `POOL` of the bunch, its parameters are initialized, and it is inserted at a random position among the successors of the bunch. The `strength` is unused. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no bunch can grow. The wrapper records the lineage, and drops the offspring if it is not valid.

## Pseudocode

```text
offspring ← clone of parent                                              # [1]
candidates ← macro bunches that can grow                                 # [2]
if none: fail                                                            # [2]
node ← random candidate; macros ← its successors                         # [3]
type ← random element of its POOL; new ← unroll_selement(type)           # [4]
link node → new                                                          # [5]
if the bunch has macros: put new at a random position                    # [6]
initialize_subtree(new)                                                  # [7]
return [offspring]                                                       # [8]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def add_macro_to_bunch(parent: Individual, strength: float = 1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = list(select_nodes(G, element=MacroBunch, growable=True, order='genome'))
    if not candidates:
        raise ByronOperatorFailure
    # [step 3]
    node = rrandom.choice(candidates)
    macros_in_bunch = list(get_successors(NodeReference(G, node)))
    # [step 4]
    new_macro_type = rrandom.choice(G.nodes[node]['_selement'].POOL)
    new_macro = unroll_selement(new_macro_type, G)
    # [step 5]
    G.add_edge(node, new_macro.node, _type=FRAMEWORK)
    # [step 6]
    # NOTE[CC]: move the new macro to its place before initializing it, so that
    # its local
    # references see their true siblings (18-dec-2026)
    if len(macros_in_bunch) > 0:
        i = rrandom.random_int(0, len(macros_in_bunch) + 1)
        set_successors_order(NodeReference(G, node), macros_in_bunch[:i] + [new_macro.node] + macros_in_bunch[i:])
    # [step 7]
    initialize_subtree(new_macro)
    # [step 8]
    return [offspring]
```
