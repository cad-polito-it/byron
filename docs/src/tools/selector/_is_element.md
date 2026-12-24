# _is_element

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Tells whether an element is an instance of a class, or, if `element` is a string, whether its class has that name (a class made by the framework equals its name, see [`SElementMeta`](../../classes/selement/SElementMeta.md)). Used by [`select_nodes`](select_nodes.md).

## Implementation

```python
def _is_element(selement: SElement, element: type | str) -> bool:
    if isinstance(element, str):
        # a class made by the framework equals its name (see SElementMeta)
        return type(selement) == element  # noqa: E721
    return isinstance(selement, element)
```
