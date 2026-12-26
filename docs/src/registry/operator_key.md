# operator_key

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 26-Dec-2026 12:00:00 |

## Overview

Returns the key of a genetic operator in the saved states: its module and its qualified name, joined by a dot (e.g., `byron.operators.mutations.<name>`), the same two items that index the registry. Two operators with the same `__name__`, such as an operator of the user named like a built-in one, thus have different keys. Used by [`state_to_json`](../status/state_to_json.md), [`OperatorPicker`](../ea/operator_picker/OperatorPicker.md) and [`Individual.to_json`](../classes/individual/Individual.md); the keys are read back by [`match_operators`](match_operators.md).

## Implementation

```python
def operator_key(operator: Any) -> str:
    return f'{operator.__module__}.{operator.__qualname__}'
```
