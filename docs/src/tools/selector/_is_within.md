# _is_within

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Tells whether a path holds an element instance (compared by identity) or an element of a class or with a name (`type(e) == within`, a class equals its name, see [`SElementMeta`](../../classes/selement/SElementMeta.md)). An alternative of macros also matches by its current form ([`_faces`](_faces.md)). Used by [`select_nodes`](select_nodes.md).

## Implementation

```python
def _is_within(path: tuple[SElement, ...], within: Any) -> bool:
    if isinstance(within, SElement):
        return any(e is within for e in path)
    # `==`, not `is`: a class equals its name (see SElementMeta)
    return any(type(s) == within for e in path for s in _faces(e))  # noqa: E721
```
