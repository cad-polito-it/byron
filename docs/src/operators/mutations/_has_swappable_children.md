# _has_swappable_children

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 21-Dec-2026 14:21:31 |
| **Commit** | [`c9cb92a`](https://github.com/cad-polito-it/byron/commit/c9cb92acac92cc7d39938c257b11faf96a9b38e1) *feat(operators)!: abort no-op offspring and count outcomes per call* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether a frame has two children that may trade places: the node filter (`where`) of [`shuffle_frame`](shuffle_frame.md).

## Implementation

```python
def _has_swappable_children(view: NodeView) -> bool:
    return bool(_swappable_groups(view.graph, view.node))
```
