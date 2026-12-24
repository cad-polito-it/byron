# _is_element

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

Tells whether something is the class of an element of the framework (a subclass of [`SElement`](../../classes/selement/SElement.md)).

## Implementation

```python
def _is_element(element: Any) -> bool:
    return isinstance(element, type) and issubclass(element, SElement)
```
