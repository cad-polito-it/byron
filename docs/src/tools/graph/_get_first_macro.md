# _get_first_macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the first macro of a subtree, in preorder, or `None`. Only the `_type` of the nodes is read, so it works on plain genomes.

## Implementation

```python
def _get_first_macro(root: int, G: nx.MultiDiGraph) -> int | None:
    return next(select_nodes(G, kind=MACRO, within=root, include_zero=True), None)
```
