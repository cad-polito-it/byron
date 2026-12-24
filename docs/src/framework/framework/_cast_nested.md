# _cast_nested

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
