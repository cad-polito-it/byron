# _has_swappable_children

.

| | |
| --- | --- |
| Source | `operators/mutations.py` |
| Code last changed | `c9cb92a`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: abort no-op offspring and count outcomes per call) |
| Page written | 2026-12-24 |


## Overview

Tells whether a frame has two children that may trade places: the node filter (`where`) of [`shuffle_frame`](shuffle_frame.md).

## Implementation

```python
def _has_swappable_children(view: NodeView) -> bool:
    return bool(_swappable_groups(view.graph, view.node))
```
