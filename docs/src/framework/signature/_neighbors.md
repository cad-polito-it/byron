# _neighbors

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Returns the elements an element refers to, in a fixed order, resolved and without what is not an element: the children of a sequence, the alternatives of an alternative, the unique elements of the pool of a bunch (in order), the parameters of a macro (sorted by name), and, for any element, its target frame, its wrapped parameter (shared parameters) and its forced parent. Used by [`_visit`](_visit.md).

## Implementation

```python
def _neighbors(element) -> list:
    neighbors = list()
    if issubclass(element, FrameSequence):
        neighbors += element.SEQUENCE
    elif issubclass(element, FrameAlternative):
        neighbors += element.ALTERNATIVES
    elif issubclass(element, (MacroBunch, FrameBunch)):
        neighbors += dict.fromkeys(element.POOL)  # unique, in order
    if issubclass(element, Macro):
        neighbors += [element.PARAMETERS[k] for k in sorted(element.PARAMETERS)]
    neighbors += [getattr(element, 'TARGET_FRAME', None), getattr(element, 'WRAPPED', None), element.FORCED_PARENT]
    return [n for n in map(_resolve, neighbors) if _is_element(n)]
```
