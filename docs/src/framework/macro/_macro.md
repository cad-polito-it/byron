# _macro

Function.

| | |
| --- | --- |
| Source | `framework/macro.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

Builds and caches the class of a macro. The cache (`lru_cache`, typed) makes equal arguments give the same class; the types of the extra parameters are part of the key because `typed` does not look inside tuples, so `_w=1` and `_w=1.0` get different classes (fixed 17-dec-2026). `auto` is in the key too, so a string cast by [`as_macro`](as_macro.md) gets a class of its own. The class is named `Auto#` (cast from a string), `Fixed#` (no parameters) or `User#`, and gets the node check [`_check_parameters`](_check_parameters.md). Used by [`macro`](macro.md) and `as_macro`.

## Pseudocode

```text
M ← new Macro subclass with TEXT, PARAMETERS, EXTRA_PARAMETERS, SAFE_FORMAT   # [1]
name M: "Auto#" if auto | "Fixed#" if no parameters | "User#"                 # [2]
add the node check _check_parameters                                          # [3]
return M                                                                      # [4]
```

## Known bugs

- **L22** (Low): the cache needs hashable extra parameters, so `macro('x', _foo=[1])` raises `TypeError: unhashable type`.

## Implementation

```python
@lru_cache(maxsize=None, typed=True)
def _macro(
    text: str,
    macro_parameters: tuple[tuple[str, type[ParameterABC]]],
    extra_parameters: tuple[tuple[str, Any]],
    types: tuple[type, ...],
    safe_format: bool = False,
    *,
    auto: bool = False,
) -> type[Macro]:
    # [step 1]
    class M(Macro):
        TEXT = text
        PARAMETERS = dict(macro_parameters)
        EXTRA_PARAMETERS = dict(extra_parameters) if extra_parameters else dict()
        SAFE_FORMAT = safe_format
        __slots__ = []  # Preventing the automatic creation of __dict__

    # [step 2]
    # NOTE[CC]: `auto` is part of the cache key, so a string cast by
    # `as_macro` gets a class of its own, named once, here (20-dec-2026)
    if auto:
        M._patch_info(name='Auto#')
    elif not macro_parameters:
        M._patch_info(name='Fixed#')
    else:
        M._patch_info(name='User#')
    # [step 3]
    M.add_node_check(_check_parameters)
    # [step 4]
    return M
```
