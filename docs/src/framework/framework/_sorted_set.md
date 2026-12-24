# _sorted_set

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `7a7e540`, 2026-12-20, version 0.8a2.dev0 (feat(framework): math-like notation for frames) |
| Page written | 2026-12-24 |


## Overview

Lists the elements of a collection in an order that does not change: a set or frozenset is sorted with [`_sort_key`](_sort_key.md); any other collection keeps its order. Used by the factories [`alternative`](alternative.md) and [`bunch`](bunch.md), [`_cast_nested`](_cast_nested.md) and [`_operands`](_operands.md).

## Implementation

```python
def _sorted_set(elements: abc.Collection) -> list:
    if isinstance(elements, (set, frozenset)):
        return sorted(elements, key=_sort_key)
    return list(elements)
```
