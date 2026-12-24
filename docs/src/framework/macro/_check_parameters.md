# _check_parameters

Function.

| | |
| --- | --- |
| Source | `framework/macro.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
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
