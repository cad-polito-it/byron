# _root

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the tree under `NODE_ZERO` that holds a node, as its root: climbs the predecessors until the parent is `NODE_ZERO`. Used by [`_copy_global_targets`](_copy_global_targets.md).

## Implementation

```python
def _root(G, node) -> int:
    while (parent := get_predecessor(NodeReference(G, node))) != NODE_ZERO:
        node = parent
    return node
```
