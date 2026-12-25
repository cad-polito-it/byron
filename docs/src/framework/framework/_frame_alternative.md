# _frame_alternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Returns the class of an alternative with at least one frame among its forms, a subclass of [`FrameAlternative`](../../classes/frame/FrameAlternative.md) whose successor is a form drawn uniformly. The caller, [`alternative`](alternative.md), checks the arguments, gives the class its name, and adds it to `SE_DIRECTORY`.

## Implementation

```python
def _frame_alternative(
    alternatives: tuple[type[SElement], ...], extra_parameters: dict, max_instances: int | None
) -> type[FrameABC]:
    class T(FrameAlternative, FrameABC):
        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives
        EXTRA_PARAMETERS = extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            return [rrandom.choice(T.ALTERNATIVES)]

    return T
```
