> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# shuffle_subsections

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Reorders the subsections of a section, that is, the child frames of a frame, by swapping random pairs of them, as `shuffle_macrobunch` does with the macros of a bunch. The subtrees of the subsections, their parameters and their references are left untouched, and the macros among the children of the section keep their positions. At least one swap is always done; `strength` is the probability of each further swap, up to `len(subsections) − 1` swaps in all. The operator fails if no frame is a section, if the new order breaks the order of a `FrameSequence`, or if it leaves a local reference among the children of the section outside its allowed targets.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent);  G ← offspring.genome                                # (1)
candidates ← [s ∈ G | s is a section]                                           # (2)
if candidates = ∅: fail                                                         # (2)
s ← choice(candidates)                                                          # (3)
children ← successors(s)                                                        # (3)
slots ← [i | children[i] is a FRAME]                                            # (4)
frames ← swap_random_pairs([children[i] for i ∈ slots], strength)               # (5)
children[slots[k]] ← frames[k] for every k                                      # (4)
successors(s) ← children                                                        # (6)
if s is a FrameSequence and types(children) ≠ s.SEQUENCE: fail                  # (7)
for each local reference r of the children:                                     # (8)
    if r.value ∉ r.potential_targets: fail                                      # (8)
return [offspring]                                                              # (9)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the sections (`_is_section`): the `FRAME` nodes with at least two children of type `FRAME` along `FRAMEWORK` edges, the subsections. In a `FrameSequence`, at least two subsections must be of the same type, because the grammar fixes the type of each position and only frames of the same type can trade places. A `FrameAlternative` has a single child, a `MacroBunch` has only macros, and `NODE_ZERO` is a macro, so none of them is ever a section. If there are no sections, abort with `ByronOperatorFailure`.
3. Pick one section uniformly at random, and read the ordered list of its children.
4. Record the positions (slots) of the subsections among the children: only these positions are shuffled, so the macros among the children of a sequence stay where they are.
5. Shuffle the subsections with `_swap_random_pairs`, the loop shared with `shuffle_macrobunch`: swap two distinct positions, drawn uniformly among the ordered pairs, until the order differs from the original one; then swap once more while fewer than `len(subsections) − 1` swaps have been done and `rrandom.random_float()` is below `strength`. The comparison is on the node order, so swapping two subsections with identical content counts as a change. With `strength == 0` exactly one swap is done, and the cap keeps the loop finite at `strength == 1`.
6. Reorder the children of the section (`set_successors_order`), which puts its `FRAMEWORK` edges in the new order, the order in which the phenotype writes the children (before 18-Dec-2026 the phenotype ignored it, so the operator never changed the text, H5). Every subsection keeps its subtree, its parameters and its `LINK` edges.
7. If the section is a `FrameSequence`, check that the type of each child still matches the type that the grammar puts at its position (`SEQUENCE`), and abort with `ByronOperatorFailure` otherwise. Swapping two subsections of different types breaks it. The check is needed because the validity checks of frames count instances and children, but not their order.
8. Check every local reference of the children of the section (`_has_broken_local_references`): a macro child may reference a sibling subsection that is now on its forbidden side, such as a backward-only jump whose target was moved after it. If so, abort with `ByronOperatorFailure`. The references inside the subsections are not checked: their siblings do not move. Global references are not checked either, since their targets depend on the frame type, not on the position.
9. Return the offspring as a one-element list.
10. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
