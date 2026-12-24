# _operands

Function.

| | |
| --- | --- |
| Source | `framework/framework.py` |
| Code last changed | `7a7e540`, 2026-12-20, version 0.8a2.dev0 (feat(framework): math-like notation for frames) |
| Page written | 2026-12-24 |


## Overview

Lists the elements an operand brings to the frame of an operator (`|` or `-`). An operand of the same kind is spliced, so that `A | B | C` is one alternative of three and `A - B - C` one sequence of three: a set for `|`, a list or tuple for `-`, and a frame built by the same operator that has kept its automatic name (`BYRON_OPERATOR`). Any other operand is a single element. Used by [`combine_elements`](combine_elements.md).

## Implementation

```python
def _operands(operator: str, element: Any) -> list:
    if operator == '|' and isinstance(element, (set, frozenset)):
        return _sorted_set(element)
    if operator == '-' and isinstance(element, (list, tuple)):
        return list(element)
    if isinstance(element, type) and element.__dict__.get('BYRON_OPERATOR') == (operator, element.BYRON_CLASS_ID):
        return list(element.ALTERNATIVES if operator == '|' else element.SEQUENCE)
    return [element]
```
