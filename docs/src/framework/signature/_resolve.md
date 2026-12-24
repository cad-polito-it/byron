# _resolve

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Turns the name of an element into its class, looking it up in `SE_DIRECTORY` (a class equals its name); anything else, or a name that is not defined, is returned as it is.

## Implementation

```python
def _resolve(element: Any) -> Any:
    if isinstance(element, str):
        return next((e for e in SE_DIRECTORY if e == element), element)
    return element
```
