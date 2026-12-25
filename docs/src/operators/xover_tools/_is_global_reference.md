# _is_global_reference

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:28 |

## Overview

Tells whether a node attribute is a global reference (a [`ParameterGlobalReferenceABC`](../../classes/parameter/ParameterGlobalReferenceABC.md)).

## Implementation

```python
def _is_global_reference(param: Any) -> bool:
    return isinstance(param, ParameterABC) and isinstance(param.reference, ParameterGlobalReferenceABC)
```
