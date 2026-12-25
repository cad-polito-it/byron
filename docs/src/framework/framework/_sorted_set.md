# _sorted_set

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Lists the elements of a collection in an order that does not change: a set or frozenset is sorted with [`_sort_key`](_sort_key.md); any other collection keeps its order. Used by the factories [`alternative`](alternative.md) and [`bunch`](bunch.md), whose direct argument may be a set.

## Implementation

```python
def _sorted_set(elements: abc.Collection) -> list:
    if isinstance(elements, (set, frozenset)):
        return sorted(elements, key=_sort_key)
    return list(elements)
```
