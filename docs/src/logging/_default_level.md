# _default_level

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the level of the logger `byron` when Byron sets it up: the level of the profile that `auto` picks (see `byron.profiles`). WARNING under pytest, INFO in a notebook, and otherwise INFO if asserts are enabled (`__debug__`), WARNING under `-O`. Used by [`setup_logger`](setup_logger.md).

## Pseudocode

```text
if test_mode: return WARNING            # [1]
if notebook_mode: return INFO           # [2]
return INFO if __debug__ else WARNING   # [3]
```

## Implementation

```python
def _default_level() -> int:
    # [step 1]
    if test_mode:
        return WARNING
    # [step 2]
    if notebook_mode:
        return INFO
    # [step 3]
    # NOTE[CC]: the levels of the profiles 'debug' and 'production'; it was
    # DEBUG with the paranoia checks, INFO without (19-dec-2026)
    return INFO if __debug__ else WARNING
```
