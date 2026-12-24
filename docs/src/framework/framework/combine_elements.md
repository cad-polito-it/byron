# combine_elements

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `7a7e540`, 2026-12-20, version 0.8a2.dev0 (feat(framework): math-like notation for frames) |
| Page written | 2026-12-24 |


## Overview

Builds the frame of `left | right` (an alternative) or `left - right` (a sequence). Both operands must be elements of a framework, strings, lists, tuples or sets; otherwise it returns `NotImplemented` and Python goes on as usual (e.g., building a union type for `SElement | None`). The frame is marked with the operator and its id, so that a later operator of the same kind splices its elements, until the frame gets a name of its own. It implements the operators of the metaclass of the elements ([`SElementMeta`](../../classes/selement/SElementMeta.md)).

## Pseudocode

```text
if not frame-like(left) or not frame-like(right): return NotImplemented   # [1]
elements ← operands(left) + operands(right)                               # [2]
frame ← alternative(elements) if '|' else sequence(elements)              # [3]
frame.BYRON_OPERATOR ← (operator, frame id)                               # [4]
return frame                                                              # [4]
```

## Implementation

```python
def combine_elements(operator: str, left: Any, right: Any) -> type[FrameABC] | Any:
    # [step 1]
    if not (_is_frame_like(left) and _is_frame_like(right)):
        return NotImplemented
    # [step 2]
    elements = _operands(operator, left) + _operands(operator, right)
    # [step 3]
    frame = alternative(elements) if operator == '|' else sequence(elements)
    # [step 4]
    frame.BYRON_OPERATOR = (operator, frame.BYRON_CLASS_ID)
    return frame
```
