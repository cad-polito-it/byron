# as_frame

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Casts an element of the framework to a frame. A frame is returned as it is. A list or a tuple becomes a sequence and a set an alternative ([`_cast_nested`](_cast_nested.md)). A macro, or a string (cast to a fixed macro by [`as_macro`](../macro/as_macro.md)), becomes a sequence of one macro, and the same macro always gives the same sequence (cached in `_UPSCALED_MACROS`). Anything else fails a paranoia check.

## Pseudocode

```text
if list, tuple, set or frozenset: return _cast_nested(element)   # [1]
if string or macro:                                              # [2]
    macro ← as_macro(element)                                    # [2]
    if not cached: cache sequence([macro])                       # [2]
    return the cached sequence                                   # [2]
assert element is a frame class; return element                  # [3]
```

## Implementation

```python
def as_frame(element: FrameLike) -> type[FrameABC]:
    # [step 1]
    if isinstance(element, (list, tuple, set, frozenset)):
        return _cast_nested(element)
    # [step 2]
    if isinstance(element, str) or issubclass(element, Macro):
        macro_ = as_macro(element)
        if macro_ not in _UPSCALED_MACROS:
            _UPSCALED_MACROS[macro_] = sequence([macro_])
        return _UPSCALED_MACROS[macro_]
    # [step 3]
    assert check_valid_types(element, FrameABC, subclass=True)
    return element
```
