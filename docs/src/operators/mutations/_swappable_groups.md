# _swappable_groups

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 21-Dec-2026 14:21:31 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Lists the groups of positions of the children of a frame that may trade places. In a [`FrameBunch`](../../classes/frame/FrameBunch.md): all the positions, if there are at least two. In a [`FrameSequence`](../../classes/frame/FrameSequence.md): the positions of each class that holds at least two children, in the order of their first child. In any other node: none. Used by [`shuffle_frame`](shuffle_frame.md) and [`_has_swappable_children`](_has_swappable_children.md).

## Pseudocode

```text
children ← successors of node; element ← its element                    # [1]
if a FrameBunch: return [all positions] if ≥ 2 children else []         # [2]
if not a FrameSequence: return []                                        # [3]
groups ← positions grouped by the class of the child                     # [4]
return the groups with at least two positions                            # [5]
```

## Implementation

```python
def _swappable_groups(G, node) -> list[list[int]]:
    # [step 1]
    children = list(get_successors(NodeReference(G, node)))
    element = G.nodes[node]['_selement']
    # [step 2]
    if isinstance(element, FrameBunch):
        return [list(range(len(children)))] if len(children) >= 2 else []
    # [step 3]
    if not isinstance(element, FrameSequence):
        return []
    # [step 4]
    groups: dict[type, list[int]] = dict()
    for i, c in enumerate(children):
        groups.setdefault(type(G.nodes[c]['_selement']), list()).append(i)
    # [step 5]
    return [g for g in groups.values() if len(g) >= 2]
```
