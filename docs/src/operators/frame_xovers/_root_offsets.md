# _root_offsets

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/frame_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/frame_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Gives the offsets of the targets of the local references of a node: it maps the key of each local reference of the node that points to a sibling to the position of the target among the siblings minus the position of the node (−1 is the previous sibling, 0 the node itself). Only a macro has parameters, so the result is empty for a frame. Used by [`_swap_frame`](_swap_frame.md), to keep the relative target of the references of the root of the donor subtree.

## Implementation

```python
def _root_offsets(G, node) -> dict[str, int]:
    siblings = _children(G, get_predecessor(NodeReference(G, node)))
    position = {s: i for i, s in enumerate(siblings)}
    here = position[node]
    return {
        k: position[p.value] - here for k, p in G.nodes[node].items() if _is_local_reference(p) and p.value in position
    }
```
