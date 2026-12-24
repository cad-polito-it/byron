# _describe_check

Function.

| | |
| --- | --- |
| Source | `operators/initializers.py` |
| Code last changed | `94158eb`, 2026-12-18, version 0.8a1.dev68 (fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34) |
| Page written | 2026-12-24 |


## Overview

Gives the name of a node check, with its keyword arguments if it is a `functools.partial` (e.g., `_check_instances_number(max_instances=3)`). Used by [`_failed_check`](_failed_check.md).

## Implementation

```python
def _describe_check(check: Callable) -> str:
    if isinstance(check, partial):
        arguments = ', '.join(f'{k}={v!r}' for k, v in check.keywords.items())
        return f"{getattr(check.func, '__qualname__', check.func)}({arguments})"
    return getattr(check, '__qualname__', repr(check))
```
