# _modules_being_imported

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the names of the modules being imported, innermost first, read from the frames of the import machinery on the stack (an implementation detail of CPython). If they cannot be read, the list is empty. Used by [`_requested_profile`](_requested_profile.md) and [`apply_profile`](apply_profile.md).

## Pseudocode

```text
modules ← []                                                           # [1]
for each frame, from the innermost:                                     # [2]
    if its file is the frozen importlib and local `name` is a str: add it   # [3]
on AttributeError, ValueError: stop                                     # [4]
return modules                                                         # [5]
```

## Implementation

```python
def _modules_being_imported() -> list[str]:
    # [step 1]
    modules = list()
    try:
        # [step 2]
        frame = sys._getframe()
        while frame is not None:
            # [step 3]
            if frame.f_code.co_filename.startswith('<frozen importlib'):
                module = frame.f_locals.get('name')
                if isinstance(module, str):
                    modules.append(module)
            frame = frame.f_back
    # [step 4]
    # no sys._getframe, or no frame
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (AttributeError, ValueError):
        pass
    # [step 5]
    return modules
```
