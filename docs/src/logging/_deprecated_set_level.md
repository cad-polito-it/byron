# _deprecated_set_level

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 12:56:04 |

## Overview

Installed on the logger `byron` as an instance attribute named `setLevel`, so that `byron.logger.setLevel(level)` issues a deprecation warning (see [`deprecation_warning`](../user_messages/messaging/deprecation_warning.md)) and then calls [`set_level`](set_level.md) with the same argument. The logger stays a plain `logging.Logger`. Byron itself sets the threshold through the saved original method (`_set_threshold`, `Logger.setLevel`), which neither warns nor recurses. The warning is a `DeprecationWarning`, shown by Python only where the code that calls it is in `__main__` (and by pytest, unless filtered).

## Pseudocode

```text
warn: byron.logger.setLevel is deprecated, expected byron.logging.set_level    # [1]
set_level(level)                                                               # [2]
```

## Implementation

```python
def _deprecated_set_level(level: int | str) -> None:
    # NOTE[GX]: `byron.logger.setLevel` is deprecated in favor of `set_level`;
    # a lazy import, as `user_messages` imports this module (24-dec-2026)
    from byron.user_messages import deprecation_warning

    # [step 1]
    deprecation_warning("'byron.logger.setLevel' is deprecated: expected 'byron.logging.set_level' — same arguments")
    # [step 2]
    set_level(level)
```
