# _assemble

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives a bunch of an offspring the macros of a plan. `G` is a clone of the genome of parent `receiver`, and the other parent is the donor. The macros of the plan taken from the receiver are kept and its other macros are removed; those taken from the donor are copied ([`_copy_subtrees`](../xover_tools/_copy_subtrees.md)), with the packed trees of their frame parameters and the trees that their global references need ([`_copy_global_targets`](../xover_tools/_copy_global_targets.md)). The new children are linked and put in the order of the plan. Each local reference of the new bunch then gets the macro at the same offset it had in its old bunch, if the new bunch has one, and every reference without a legal target gets a new one ([`_repair_references`](../xover_tools/_repair_references.md), which raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if it cannot).

## Pseudocode

```text
taken ← indexes of the plan that come from the donor; old ← those donor children   # [1]
new ← copy of the subtrees of old (with packed trees); copy the global targets     # [2]
kept ← own children of the plan; remove the subtrees of the others                 # [3]
link bunch → each new node                                                         # [4]
new_children ← own or copied nodes, in the order of the plan; set the order        # [5]
for each position: local references ← child at position + offset, or ∅            # [6]
_repair_references(G)                                                              # [7]
```

## Implementation

```python
def _assemble(G, bunch, own, donor, donor_children, receiver, plan, offsets) -> None:
    # [step 1]
    taken = [i for p, i in plan if p != receiver]
    old = [donor_children[i] for i in taken]
    # [step 2]
    copies: dict[int, int] = dict()
    new = _copy_subtrees(donor, old, G, copies=copies)
    _copy_global_targets(donor, old, G, new, copies)
    # [step 3]
    kept = {own[i] for p, i in plan if p == receiver}
    remove_nodes(G, [n for c in own if c not in kept for n in _subtree(G, c)])
    # [step 4]
    for node in new:
        G.add_edge(bunch, node, _type=FRAMEWORK)
    # [step 5]
    copy_of = dict(zip(taken, new))
    new_children = [own[i] if p == receiver else copy_of[i] for p, i in plan]
    set_successors_order(NodeReference(G, bunch), new_children)
    # [step 6]
    for position, (p, i) in enumerate(plan):
        for key, offset in offsets[p][i].items():
            target = position + offset
            G.nodes[new_children[position]][key].value = new_children[target] if 0 <= target < len(plan) else None
    # [step 7]
    _repair_references(G)
```
