# _macro_target

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 20-Dec-2026 09:21:45 |
| **Commit** | [`3664876`](https://github.com/cad-polito-it/byron/commit/3664876699d2776f4e4a6012d809fba7ea3e01ff) *feat(framework)!: create new global reference targets only in bunches* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the macro that a global reference targets, or `None` for a frame. Macros are not in `SE_DIRECTORY`, so a name is a macro only if a macro bunch of the directory has it in its pool; otherwise it is a frame, or an element not defined yet. A class that is a macro is returned as it is. Used by [`global_reference`](global_reference.md) and [`_global_reference`](_global_reference.md).

## Implementation

```python
def _macro_target(target):
    if isinstance(target, str):
        pools = (b.POOL for b in SE_DIRECTORY if issubclass(b, MacroBunch))
        return next((m for pool in pools for m in pool if m == target), None)
    return target if isinstance(target, type) and issubclass(target, Macro) else None
```
