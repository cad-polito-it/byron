# _operands

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Lists the elements an operand brings to the result of `|` or `+`. An operand built by the same operator, that has kept its automatic name (`BYRON_OPERATOR`), is spliced, so that `A | B | C` is one alternative of three and `A + B + C` one sequence of three. A group in square brackets is a single element, whatever it holds: `[A | B] | C` is an alternative of two. Any other operand is a single element. Used by [`combine_elements`](combine_elements.md).

## Implementation

```python
def _operands(operator: str, element: Any) -> list:
    if isinstance(element, list):
        return [_ungroup(element)]
    if isinstance(element, type) and element.__dict__.get('BYRON_OPERATOR') == (operator, element.BYRON_CLASS_ID):
        return list(element.ALTERNATIVES if operator == '|' else element.SEQUENCE)
    return [element]
```
