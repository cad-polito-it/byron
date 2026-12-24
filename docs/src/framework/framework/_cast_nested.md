# _cast_nested

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `7a7e540`, 2026-12-20, version 0.8a2.dev0 (feat(framework): math-like notation for frames) |
| Page written | 2026-12-24 |


## Overview

Casts a list or a tuple to a sequence frame, and a set to an alternative frame (with its elements in a fixed order). Anything else is returned as it is, and checked by the factory that called it. Used by [`alternative`](alternative.md), [`sequence`](sequence.md), [`bunch`](bunch.md) and [`as_frame`](as_frame.md).

## Implementation

```python
def _cast_nested(element: Any) -> Any:
    if isinstance(element, (list, tuple)):
        return sequence(list(element))
    if isinstance(element, (set, frozenset)):
        return alternative(_sorted_set(element))
    return element
```
