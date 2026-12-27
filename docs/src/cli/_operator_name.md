# _operator_name

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 26-Dec-2026 12:00:00 |

## Overview

Returns the name of the operator that created a saved individual, without its module (see [`operator_key`](../registry/operator_key.md)), or an empty string if there is none. Used by [`list_individuals`](list_individuals.md) and [`slowest_problems`](slowest_problems.md).

## Implementation

```python
def _operator_name(individual: dict) -> str:
    # the module is dropped, for the reader (see registry.operator_key)
    return (individual.get('lineage', dict()).get('operator') or '').rsplit('.', 1)[-1]
```
