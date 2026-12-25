# setup_logger

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 24-Dec-2026 12:56:04 |
| **Commit** | [`2d7f89f`](https://github.com/cad-polito-it/byron/commit/2d7f89f610c7d208de2d68ea89372a35a2415d50) *feat(logging): deprecate byron.logger.setLevel in favor of set_level* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Sets up the logging of Byron: the logger `byron` gets Byron's handler, which writes on the console of the progress bars, and stops propagating to the root logger; its level is set only if it has none, to [`_default_level()`](_default_level.md). Nothing else is touched: the root logger, the other loggers of the application and the Python warnings keep their configuration. `import byron` calls it only if the application has not set up logging yet ([`_logging_is_set_up`](_logging_is_set_up.md)); an application that has may call it to use Byron's console anyway. It is idempotent: calling it again adds no handler and keeps a level set in the meantime.

## Pseudocode

```text
if the handler is not in logger.handlers: add it                      # [1]
logger.propagate ← False                                              # [2]
if logger.level = NOTSET: own_level ← _default_level(); set it        # [3]
```

## Implementation

```python
def setup_logger() -> None:
    # [step 1]
    if _handler not in logger.handlers:
        logger.addHandler(_handler)
    # [step 2]
    logger.propagate = False
    global _own_level
    # [step 3]
    if logger.level == logging.NOTSET:
        _own_level = _default_level()
        _set_threshold(logger, _own_level)
    # NOTE[GX]: the Python warnings are no longer captured on the logger
    # 'py.warnings' (logging.captureWarnings): Python shows them as usual
    # (19-dec-2026)
```
