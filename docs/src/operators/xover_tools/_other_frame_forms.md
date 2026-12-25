# _other_frame_forms

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Lists the forms that the node of an alternative of frames could take instead of its current one, i.e., the class of its only child. The list is empty if the node is not a [`FrameAlternative`](../../classes/frame/FrameAlternative.md), or if it has a single form. Used by [`_change_frame_form`](_change_frame_form.md), by the genetic operator [`frame_alternative_mutation`](../mutations/frame_alternative_mutation.md), and by the frame parameters ([`_mutate_packed_tree`](../../framework/parameter_structural_global/_mutate_packed_tree.md)).

## Implementation

```python
def _other_frame_forms(G: nx.MultiDiGraph, node: int) -> list[type[SElement]]:
    selement = G.nodes[node]['_selement']
    if not isinstance(selement, FrameAlternative):
        return []
    (child,) = _children(G, node)
    return [a for a in type(selement).ALTERNATIVES if a is not type(G.nodes[child]['_selement'])]
```
