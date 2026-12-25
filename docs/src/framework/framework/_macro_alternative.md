# _macro_alternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Returns the class of an alternative of macros, a subclass of [`MacroAlternative`](../../classes/macro/MacroAlternative.md) that holds the forms, the extra parameters and `MAX_INSTANCES`. The extra parameters go in `OWN_EXTRA_PARAMETERS`, as `EXTRA_PARAMETERS` is a property that adds those of the current form. The caller, [`alternative`](alternative.md), checks the arguments, gives the class its name, and adds it to `SE_DIRECTORY`.

## Implementation

```python
def _macro_alternative(
    alternatives: tuple[type[Macro], ...], extra_parameters: dict, max_instances: int | None
) -> type[MacroAlternative]:
    class T(MacroAlternative):
        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives
        OWN_EXTRA_PARAMETERS = extra_parameters
        MAX_INSTANCES = max_instances

    return T
```
