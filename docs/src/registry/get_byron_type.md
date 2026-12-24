# get_byron_type

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

Returns the `type` attribute of an object decorated by Byron (a genetic operator or a fitness function), or `None` for any other object. An object is recognized by the attribute `_byron_` equal to `BYRON_TAG`, plus the attribute `type`. The EAs and `byron.status` use it to discover the built-in operators.

## Pseudocode

```text
if `_byron_` missing ∨ ≠ BYRON_TAG ∨ `type` missing: return None      # [1]
return object.type                                                    # [2]
```

## Implementation

```python
def get_byron_type(object: Any) -> str | None:
    # [step 1]
    if not hasattr(object, '_byron_') or object._byron_ != BYRON_TAG or not hasattr(object, "type"):
        return None
    # [step 2]
    return object.type
```
