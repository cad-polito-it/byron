# _mutate_one

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Mutates one of the given parameters, drawn uniformly, with `strength`. It is the step of [`_mutate_packed_tree`](_mutate_packed_tree.md) for a macro.

## Implementation

```python
def _mutate_one(parameters: list[ParameterABC], strength: float) -> None:
    rrandom.choice(parameters).mutate(strength)
```
