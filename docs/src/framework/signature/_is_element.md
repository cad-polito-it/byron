# _is_element

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Tells whether something is the class of an element of the framework (a subclass of [`SElement`](../../classes/selement/SElement.md)).

## Implementation

```python
def _is_element(element: Any) -> bool:
    return isinstance(element, type) and issubclass(element, SElement)
```
