# _check_parameters

Function.

| | |
| --- | --- |
| Source | `framework/macro.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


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
