# _check_assert

Function.

| | |
| --- | --- |
| Source | `global_symbols.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

Sets the global `paranoia_mode` to true and returns `True`. It is only called inside an `assert` at import time (`assert _check_assert()`), so that `paranoia_mode` is true when asserts are enabled and false under `python -O`. The flag lets the code know whether its consistency checks run.

## Pseudocode

```text
paranoia_mode ← True       # [1]
return True                # [2]
```

## Implementation

```python
def _check_assert() -> bool:
    # [step 1]
    # runs only if asserts are enabled
    global paranoia_mode
    paranoia_mode = True
    # [step 2]
    # always true, so that the assert passes
    return True


paranoia_mode = False
assert _check_assert()
```
