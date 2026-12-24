# _is_frame_like

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
