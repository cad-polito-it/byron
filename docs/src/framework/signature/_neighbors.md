# _neighbors

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Returns the elements an element refers to, in a fixed order, resolved and without what is not an element: the children of a sequence, the forms of an alternative of macros, frames or parameters, the unique elements of the pool of a bunch (in order), the parameters of a plain macro (sorted by name; those of an alternative of macros belong to its forms), and, for any element, its target frame, its wrapped parameter (shared parameters) and its forced parent. Used by [`_visit`](_visit.md).

## Implementation

```python
def _neighbors(element: type[SElement]) -> list[type[SElement]]:
    neighbors = list()
    if issubclass(element, FrameSequence):
        neighbors += element.SEQUENCE
    elif issubclass(element, (FrameAlternative, MacroAlternative, ParameterAlternative)):
        neighbors += element.ALTERNATIVES
    elif issubclass(element, (MacroBunch, FrameBunch)):
        neighbors += dict.fromkeys(element.POOL)  # unique, in order
    if issubclass(element, Macro) and not issubclass(element, MacroAlternative):
        neighbors += [element.PARAMETERS[k] for k in sorted(element.PARAMETERS)]
    neighbors += [getattr(element, 'TARGET_FRAME', None), getattr(element, 'WRAPPED', None), element.FORCED_PARENT]
    return [n for n in map(_resolve, neighbors) if _is_element(n)]
```
