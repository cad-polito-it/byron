# get_operators

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 22-Dec-2026 12:50:58 |
| **Commit** | [`1839ad1`](https://github.com/cad-polito-it/byron/commit/1839ad1cda2bc40c2450fcb4bfea3fe3a50a9a6e) *fix(sys): match the operators table sections by kind* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

Lists the genetic operators in the order of their registration: first the built-in ones, in the order they are defined, then those registered with [`genetic_operator`](../registry/genetic_operator.md) elsewhere, e.g., in a user script. The EAs draw operators in this order, so it must not change, or seeded results change; it does not depend on the sorted `__all__` of the modules. Used by [`simple_ea`](../ea/simple_ea/simple_ea.md), the statistics and the checkpoints.

## Implementation

```python
def get_operators() -> list:
    # NOTE[GX]: list the operators in the order of registration, not of the
    # star imports, so that the `__all__` can be sorted (22-dec-2026)
    return list(registry.GENETIC_OPERATORS.values())
```
