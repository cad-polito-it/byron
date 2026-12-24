# shuffle_frame

Mutation.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 21-Dec-2026 14:21:31 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Mutation (`num_parents=1`): swaps children inside a random frame of a clone of the parent. It was `shuffle_subsections`, which swapped only the child frames of a frame; now any children that may trade places do, macros of a sequence included (22-dec-2026), and it keeps the place of the old operator in the registration order. The frame is drawn among those with two children that may trade places ([`_swappable_groups`](_swappable_groups.md)): a [`FrameBunch`](../../classes/frame/FrameBunch.md) with at least two children, any of which may take the place of another, or a [`FrameSequence`](../../classes/frame/FrameSequence.md) with two children of the same class, frames or macros, since the grammar fixes the class at each position of a sequence; in a sequence one such class is drawn. The children are swapped as in [`shuffle_macrobunch`](shuffle_macrobunch.md); the macros of a [`MacroBunch`](../../classes/frame/MacroBunch.md) are left to that operator. Only the order changes. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no frame qualifies or a local reference among the children loses its allowed target.

## Pseudocode

```text
offspring ← clone of parent                                                         # [1]
candidates ← FrameBunch and FrameSequence nodes with swappable children; if none: fail   # [2]
node ← random candidate; children ← its successors                                  # [3]
slots ← random group of swappable positions                                         # [4]
permute the children at the slots with _swap_random_pairs                           # [5]
set the order of the successors                                                     # [6]
assert a sequence still has the class of each position (paranoia)                   # [7]
if a local reference is broken: fail                                                # [8]
return [offspring]                                                                  # [9]
```

## Implementation

```python
@genetic_operator(num_parents=1)
def shuffle_frame(parent, strength=1.0) -> list[Individual]:
    # [step 1]
    offspring = parent.clone
    G = offspring.genome
    # [step 2]
    candidates = list(
        select_nodes(G, element=(FrameBunch, FrameSequence), where=_has_swappable_children, order='genome')
    )
    if not candidates:
        raise ByronOperatorFailure("No frame with children that may trade places")
    # [step 3]
    node = rrandom.choice(candidates)
    children = list(get_successors(NodeReference(G, node)))
    # [step 4]
    slots = rrandom.choice(_swappable_groups(G, node))
    # [step 5]
    for i, c in zip(slots, _swap_random_pairs([children[i] for i in slots], strength), strict=True):
        children[i] = c
    # [step 6]
    set_successors_order(NodeReference(G, node), children)
    # [step 7]
    # the validity checks see neither the order of a sequence nor the direction
    # of a local reference
    section = G.nodes[node]['_selement']
    assert not isinstance(section, FrameSequence) or all(
        type(G.nodes[c]['_selement']) is t for c, t in zip(children, section.SEQUENCE)
    ), f"{PARANOIA_VALUE_ERROR}: the swap broke the order of the sequence {section!r}"
    # [step 8]
    if _has_broken_local_references(G, children):
        raise ByronOperatorFailure("A local reference lost its allowed target")
    # [step 9]
    return [offspring]
```
