# _check_assert

| 🖌️ |  |
| --- | --- |
| **Source** | [`global_symbols.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/global_symbols.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
