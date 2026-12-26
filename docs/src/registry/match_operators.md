# match_operators

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 26-Dec-2026 12:00:00 |

## Overview

Finds the genetic operators that the keys of a saved state stand for, and returns them in a dictionary, in the order of the keys; the keys that match no operator are left out. The keys are those of [`operator_key`](operator_key.md); the plain names found in the checkpoints saved before 26-Dec-2026 are accepted too, and if more operators share a plain name, it stands for the last one, whose data were the ones saved.

## Pseudocode

```text
known ← {plain name: op} ∪ {operator_key(op): op}, for op ∈ operators   # [1]
return {key: known[key]}, for key ∈ keys, if key ∈ known                # [2]
```

## Implementation

```python
def match_operators(keys: Iterable[str], operators: Iterable[Any]) -> dict[str, Any]:
    operators = list(operators)
    # [step 1]
    # a plain name has no dots, so it is never mistaken for a key
    known = {op.__name__: op for op in operators} | {operator_key(op): op for op in operators}
    # [step 2]
    return {key: known[key] for key in keys if key in known}
```
