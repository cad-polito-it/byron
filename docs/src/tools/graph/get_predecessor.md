# get_predecessor

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Returns the parent of a node in the syntactic tree: the source of its in-edge of type `SYNTAX`, or 0 (`NODE_ZERO`) if it has none, as for `NODE_ZERO` itself.

## Implementation

```python
def get_predecessor(ref: NodeReference) -> int:
    return next((u for u, v, k in ref.graph.in_edges(ref.node, data='_type') if k == SYNTAX), 0)
```
