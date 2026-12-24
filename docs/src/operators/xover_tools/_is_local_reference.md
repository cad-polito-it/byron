# _is_local_reference

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether a node attribute is a local reference (a [`ParameterLocalReferenceABC`](../../classes/parameter/ParameterLocalReferenceABC.md)). The kinds of references are told by their ABCs, no longer by their attributes (22-dec-2026).

## Implementation

```python
def _is_local_reference(param: Any) -> bool:
    return isinstance(param, ParameterLocalReferenceABC)
```
