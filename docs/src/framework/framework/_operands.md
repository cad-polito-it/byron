# _operands

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
