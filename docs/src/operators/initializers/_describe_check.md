# _describe_check

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/initializers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/initializers.py) |
| **Code time** | 18-Dec-2026 21:36:30 |
| **Commit** | [`94158eb`](https://github.com/cad-polito-it/byron/commit/94158ebba884031e02a6d0858ce4cb66f57bb170) *fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the name of a node check, with its keyword arguments if it is a `functools.partial` (e.g., [`_check_instances_number(max_instances=3)`](../../framework/framework/_check_instances_number.md)). Used by [`_failed_check`](_failed_check.md).

## Implementation

```python
def _describe_check(check: Callable) -> str:
    if isinstance(check, partial):
        arguments = ', '.join(f'{k}={v!r}' for k, v in check.keywords.items())
        return f"{getattr(check.func, '__qualname__', check.func)}({arguments})"
    return getattr(check, '__qualname__', repr(check))
```
