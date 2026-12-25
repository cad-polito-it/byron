# combine_elements

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Builds the element of `left | right` (an [`alternative`](alternative.md): a macro, a frame or a parameter, as its forms) or of `left + right` (a [`sequence`](sequence.md)). Both operands must be elements of a framework, strings, or lists of one element, i.e., nested groups; otherwise it returns `NotImplemented` and Python goes on as usual (e.g., building a union type for `SElement | None`). The result is marked with the operator and its id, so that a later operator of the same kind splices its elements, until it gets a name of its own. It implements the operators of the metaclass of the elements ([`SElementMeta`](../../classes/selement/SElementMeta.md)).

## Pseudocode

```text
if not _is_operand(left) or not _is_operand(right): return NotImplemented   # [1]
elements ← _operands(left) + _operands(right)                               # [2]
element ← alternative(elements) if '|' else sequence(elements)              # [3]
element.BYRON_OPERATOR ← (operator, id of the element)                      # [4]
return element                                                              # [4]
```

## Implementation

```python
def combine_elements(operator: str, left: Any, right: Any) -> type[SElement] | Any:
    # [step 1]
    if not (_is_operand(left) and _is_operand(right)):
        return NotImplemented
    # [step 2]
    elements = _operands(operator, left) + _operands(operator, right)
    # [step 3]
    element = alternative(elements) if operator == '|' else sequence(elements)
    # [step 4]
    element.BYRON_OPERATOR = (operator, element.BYRON_CLASS_ID)
    return element
```
