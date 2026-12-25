# _is_operand

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Tells whether an element can be an operand of `|` and `+`: a string, a list (a nested group, whose length is checked later by [`_ungroup`](_ungroup.md)), or the class of a macro, a frame or a parameter. The base classes, such as [`Macro`](../../classes/macro/Macro.md), [`FrameABC`](../../classes/frame/FrameABC.md) or [`ParameterABC`](../../classes/parameter/ParameterABC.md), are not operands, so that `SElement | None` in an annotation is still a union type. Used by [`combine_elements`](combine_elements.md).

## Implementation

```python
def _is_operand(element: object) -> bool:
    if isinstance(element, (str, list)):
        return True
    if not isinstance(element, type):
        return False
    if issubclass(element, ParameterABC):
        return element.__module__ != ParameterABC.__module__
    return issubclass(element, (Macro, FrameABC)) and not any(element is a for a in _ABSTRACT_ELEMENTS)
```
