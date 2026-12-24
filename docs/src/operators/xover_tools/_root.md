# _root

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Gives the tree under `NODE_ZERO` that holds a node, as its root: climbs the predecessors until the parent is `NODE_ZERO`. Used by [`_copy_global_targets`](_copy_global_targets.md).

## Implementation

```python
def _root(G, node) -> int:
    while (parent := get_predecessor(NodeReference(G, node))) != NODE_ZERO:
        node = parent
    return node
```
