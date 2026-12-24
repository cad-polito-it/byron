# _is_element

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Tells whether something is the class of an element of the framework (a subclass of [`SElement`](../../classes/selement/SElement.md)).

## Implementation

```python
def _is_element(element: Any) -> bool:
    return isinstance(element, type) and issubclass(element, SElement)
```
