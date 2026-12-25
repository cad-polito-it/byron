# _holds_references

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/shared.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/shared.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:10:56 |

## Overview

Tells whether a parameter is a reference ([`ParameterStructuralABC`](../../classes/parameter/ParameterStructuralABC.md)), or an alternative of parameters ([`ParameterAlternative`](../../classes/parameter/ParameterAlternative.md)) that may take the form of one, at any level. Such a parameter cannot be shared: its target belongs to its own node. Used by [`make_shared_parameter`](make_shared_parameter.md).

## Implementation

```python
def _holds_references(parameter: type[ParameterABC]) -> bool:
    return issubclass(parameter, ParameterStructuralABC) or (
        issubclass(parameter, ParameterAlternative) and any(_holds_references(a) for a in parameter.ALTERNATIVES)
    )
```
