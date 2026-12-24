# _is_within

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Tells whether a path holds an element instance (compared by identity) or an element of a class or with a name (`type(e) == within`, a class equals its name, see [`SElementMeta`](../../classes/selement/SElementMeta.md)). Used by [`select_nodes`](select_nodes.md).

## Implementation

```python
def _is_within(path: tuple[SElement, ...], within: Any) -> bool:
    if isinstance(within, SElement):
        return any(e is within for e in path)
    # `==`, not `is`: a class equals its name (see SElementMeta)
    return any(type(e) == within for e in path)  # noqa: E721
```
