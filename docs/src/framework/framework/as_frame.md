# as_frame

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Casts an element of the framework to a frame. A frame is returned as it is. A macro, or a string (cast to a fixed macro by [`as_macro`](../macro/as_macro.md)), becomes a sequence of one macro, and the same macro always gives the same sequence (cached in `_UPSCALED_MACROS`). An alternative of macros is a macro too, so it also becomes a sequence of one. A parameter is first written in a macro of its own, `'{p}'`. A list of one element is the element itself ([`_ungroup`](_ungroup.md)). Anything else fails a paranoia check.

## Pseudocode

```text
element ← _ungroup(element)                                      # [1]
if parameter: element ← macro('{p}', p=element)                  # [2]
if string or macro:                                              # [3]
    macro ← as_macro(element)                                    # [3]
    if not cached: cache sequence([macro])                       # [3]
    return the cached sequence                                   # [3]
assert element is a frame class; return element                  # [4]
```

## Implementation

```python
def as_frame(element: FrameLike) -> type[FrameABC]:
    # [step 1]
    element = _ungroup(element)
    # [step 2]
    if isinstance(element, type) and issubclass(element, ParameterABC):
        element = macro('{p}', p=element)
    # [step 3]
    if isinstance(element, str) or issubclass(element, Macro):
        macro_ = as_macro(element)
        if macro_ not in _UPSCALED_MACROS:
            _UPSCALED_MACROS[macro_] = sequence([macro_])
        return _UPSCALED_MACROS[macro_]
    # [step 4]
    assert check_valid_types(element, FrameABC, subclass=True)
    return element
```
