# _get_first_macro

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Returns the first macro of a subtree, in preorder, or `None`. Only the `_type` of the nodes is read, so it works on plain genomes.

## Implementation

```python
def _get_first_macro(root: int, G: nx.MultiDiGraph) -> int | None:
    return next(select_nodes(G, kind=MACRO, within=root, include_zero=True), None)
```
