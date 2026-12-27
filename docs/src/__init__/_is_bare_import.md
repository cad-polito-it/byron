# _is_bare_import

| 🖌️ |  |
| --- | --- |
| **Source** | [`__init__.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/__init__.py) |
| **Code time** | 27-Dec-2026 |
| **Commit** | *not committed yet* |
| **Doc time** | 27-Dec-2026 |

## Overview

Tells whether a bare `import byron` (or `import byron as ...`) is loading the package, the only case in which [`welcome`](welcome.md) is called automatically, and in which [`setup_logger(force=False)`](../logging/setup_logger.md) warns that logging was already set up. It is false for `from byron import ...`, for the import of a submodule, such as `import byron.operators` or `from byron.auto import byron`, and for `python -m byron`. It relies on the bytecode of CPython: if the frames cannot be read, it is false.

## Pseudocode

```text
frame ← the current frame; if unavailable: return False                       # [1]
walk the stack up to the first frame executing an IMPORT_NAME                 # [2]
return (it imports 'byron') ∧ (the next instruction stores it); else False    # [3]
```

## Implementation

```python
def _is_bare_import() -> bool:
    # NOTE[GX]: new, only a bare 'import byron' shows the welcome (27-dec-2026)
    import dis
    import sys

    # [step 1]
    try:
        frame = sys._getframe()
    except (AttributeError, ValueError):  # no sys._getframe, or no frame
        return False
    # [step 2]
    while frame is not None:
        if frame.f_code.co_code[frame.f_lasti] == dis.opmap['IMPORT_NAME']:
            # [step 3]
            instructions = dis.get_instructions(frame.f_code)
            statement = next(i for i in instructions if i.offset == frame.f_lasti)
            return statement.argval == 'byron' and next(instructions).opname.startswith('STORE_')
        frame = frame.f_back
    return False
```
