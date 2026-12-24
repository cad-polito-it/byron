# _subtree

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Gives the nodes of a subtree of the structure tree, in preorder; only `FRAMEWORK` edges are followed, never the `LINK` edges of the structural parameters. Used by the crossovers and by the frame parameters.

## Implementation

```python
def _subtree(G, root) -> list[int]:
    return list(select_nodes(G, within=root, include_zero=True))
```
