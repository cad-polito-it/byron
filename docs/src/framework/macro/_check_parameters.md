# _check_parameters

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/macro.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Node check of every macro: true if each parameter stored in the node, skipping the attributes that start with `_` or `%` (the type, the element and the like), holds a correct value (`is_correct` on its own value). Added to the macros by [`_macro`](_macro.md).

## Implementation

```python
def _check_parameters(node_view: NodeView) -> bool:
    return all(
        node_view.node_attributes[p].is_correct(node_view.node_attributes[p].value)
        for p in node_view.node_attributes
        if p[0] != '_' and p[0] != '%'
    )
```
