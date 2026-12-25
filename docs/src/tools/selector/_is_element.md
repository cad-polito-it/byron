# _is_element

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Tells whether an element is an instance of a class, or, if `element` is a string, whether its class has that name (a class made by the framework equals its name, see [`SElementMeta`](../../classes/selement/SElementMeta.md)). An alternative of macros also matches by its current form ([`_faces`](_faces.md)). Used by [`select_nodes`](select_nodes.md).

## Implementation

```python
def _is_element(selement: SElement, element: type | str) -> bool:
    if isinstance(element, str):
        # a class made by the framework equals its name (see SElementMeta)
        return any(type(s) == element for s in _faces(selement))  # noqa: E721
    return any(isinstance(s, element) for s in _faces(selement))
```
