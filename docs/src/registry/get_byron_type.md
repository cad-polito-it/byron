# get_byron_type

Function.

| | |
| --- | --- |
| Source | `registry.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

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
