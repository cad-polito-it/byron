# _macro_target

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 20-Dec-2026 09:21:45 |
| **Commit** | [`3664876`](https://github.com/cad-polito-it/byron/commit/3664876699d2776f4e4a6012d809fba7ea3e01ff) *feat(framework)!: create new global reference targets only in bunches (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Returns the macro that a global reference targets, or `None` for a frame. Plain macros are not in `SE_DIRECTORY`, so a name is a macro only if a macro bunch of the directory has it in its pool, or if it is an alternative of macros of the directory, or one of its forms; otherwise it is a frame, or an element not defined yet. A class that is a macro is returned as it is. Used by [`global_reference`](global_reference.md) and [`_global_reference`](_global_reference.md).

## Implementation

```python
def _macro_target(target: str | type[SElement] | None) -> type[Macro] | None:
    if isinstance(target, str):
        pools = (b.POOL for b in SE_DIRECTORY if issubclass(b, MacroBunch))
        # NOTE[CC]: the alternatives of macros are macros, listed in the
        # directory with the frames (25-dec-2026)
        alternatives = [a for a in SE_DIRECTORY if issubclass(a, MacroAlternative)]
        forms = (a.ALTERNATIVES for a in alternatives)
        return next((m for ms in chain(pools, [alternatives], forms) for m in ms if m == target), None)
    return target if isinstance(target, type) and issubclass(target, Macro) else None
```
