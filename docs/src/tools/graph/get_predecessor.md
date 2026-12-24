# get_predecessor

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `e378dc9`, 2024-08-11, version 0.8a1.dev54 (feat: Rewrite global_reference) |
| Page written | 2026-12-24 |

## Overview

Returns the parent of a node in the structure tree: the source of its in-edge of type `FRAMEWORK`, or 0 (`NODE_ZERO`) if it has none, as for `NODE_ZERO` itself.

## Implementation

```python
def get_predecessor(ref: NodeReference) -> int:
    return next((u for u, v, k in ref.graph.in_edges(ref.node, data='_type') if k == FRAMEWORK), 0)
```
