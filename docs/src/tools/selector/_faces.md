# _faces

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Lists what an element can be matched as: the element itself and, for an alternative of macros ([`MacroAlternative`](../../classes/macro/MacroAlternative.md)), its current form and the ones nested in it. A reference to a macro `M1` thus also finds the alternatives that are now in the form `M1`. Used by [`_is_element`](_is_element.md) and [`_is_within`](_is_within.md).

## Implementation

```python
def _faces(selement: SElement) -> Sequence[SElement]:
    return getattr(selement, 'faces', (selement,))
```
