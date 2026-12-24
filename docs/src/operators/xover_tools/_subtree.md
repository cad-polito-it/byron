# _subtree

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the nodes of a subtree of the structure tree, in preorder; only `FRAMEWORK` edges are followed, never the `LINK` edges of the structural parameters. Used by the crossovers and by the frame parameters.

## Implementation

```python
def _subtree(G, root) -> list[int]:
    return list(select_nodes(G, within=root, include_zero=True))
```
