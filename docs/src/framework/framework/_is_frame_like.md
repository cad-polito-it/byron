# _is_frame_like

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `7a7e540`, 2026-12-20, version 0.8a2.dev0 (feat(framework): math-like notation for frames) |
| Page written | 2026-12-24 |


## Overview

Tells whether an element can be an operand of `|` and `-`: a string, list, tuple, set or frozenset, or a macro or frame class that is not one of the abstract classes ([`SElement`](../../classes/selement/SElement.md), [`Macro`](../../classes/macro/Macro.md), [`FrameABC`](../../classes/frame/FrameABC.md), [`MacroZero`](../../classes/readymade_macros/MacroZero.md), [`SELF`](../../classes/readymade_frames/SELF.md)). The exclusion keeps `SElement | None` in annotations a plain union type. Used by [`combine_elements`](combine_elements.md).

## Implementation

```python
def _is_frame_like(element: object) -> bool:
    if isinstance(element, (str, list, tuple, set, frozenset)):
        return True
    return (
        isinstance(element, type)
        and issubclass(element, (Macro, FrameABC))
        and not any(element is a for a in _ABSTRACT_ELEMENTS)
    )
```
