# shuffle_frame

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Reorders the children of a frame by swapping random pairs of those that may trade places, as `shuffle_macrobunch` does inside a macro bunch. In a `FrameBunch` any two children may trade places; in a `FrameSequence` only two children of the same class, frames or macros, since the grammar fixes the class at each position; a `FrameAlternative` has a single child, and the macros of a `MacroBunch` are left to `shuffle_macrobunch`. The subtrees of the children, their parameters and their references are left untouched. At least one swap is always done; `strength` is the probability of each further swap. The operator aborts if no frame has two children that may trade places, or if the new order leaves a local reference among the children outside its allowed targets. It was `shuffle_subsections` until 22-Dec-2026, which swapped only the child frames of a frame, leaving out the macros of a sequence.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent);  G ← offspring.genome                                # (1)
candidates ← select_nodes(G, element=(FrameBunch, FrameSequence),               # (2)
                          where=_has_swappable_children)                        # (2)
if candidates = ∅: fail                                                         # (2)
s ← choice(candidates);  children ← successors(s)                               # (3)
slots ← choice(_swappable_groups(G, s))                                         # (4)
moved ← _swap_random_pairs([children[i] for i ∈ slots], strength)               # (5)
children[slots[k]] ← moved[k] for every k                                       # (5)
successors(s) ← children                                                        # (6)
assert s is not a FrameSequence or types(children) = s.SEQUENCE                 # (7)
for each local reference r of the children:                                     # (8)
    if r.value ∉ r.potential_targets: fail                                      # (8)
return [offspring]                                                              # (9)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect, with `select_nodes` in the order of `G.nodes`, the `FrameBunch` and `FrameSequence` nodes with two children that may trade places (`_has_swappable_children`, see `_swappable_groups`). The selector needs no filter of its own for this: `min_children` would count all the children, while a sequence needs two of the same class. If there are none, abort with `ByronOperatorFailure`.
3. Pick one frame uniformly at random, and read the ordered list of its children.
4. Pick uniformly one group of positions whose children may trade places: all the positions in a bunch, the positions of one repeated class in a sequence.
5. Shuffle the children of the group with `_swap_random_pairs`, the loop shared with `shuffle_macrobunch`: swap two distinct positions until the order differs from the original one, then once more while fewer than one less than the size of the group swaps have been done and `rrandom.random_float()` is below `strength`. The other children stay where they are.
6. Reorder the children of the frame (`set_successors_order`), which puts its `FRAMEWORK` edges in the new order, the order in which the phenotype writes the children. Every child keeps its subtree, its parameters and its `LINK` edges.
7. In paranoia mode, check that the class of each child of a sequence still matches the class that the grammar puts at its position (`SEQUENCE`): children of the same class only trade places with each other, so the order holds by construction. Before 22-Dec-2026 any two child frames could be swapped, and the operator aborted when the order broke.
8. Check every local reference of the children (`_has_broken_local_references`): a child may reference a sibling that is now on its forbidden side, such as a backward-only jump whose target was moved after it. If so, abort with `ByronOperatorFailure`. The references inside the subtrees of the children are not checked: their siblings do not move. Global references are not checked either, since their targets depend on the frame type, not on the position.
9. Return the offspring as a one-element list.
10. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid or if it equals the parent, e.g., when two children with the same content traded places, and records its lineage.
