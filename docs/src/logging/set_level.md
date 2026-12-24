# set_level

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 12:56:04 |

## Overview

Sets the threshold of the logger `byron`: messages below `level` are dropped. The level is a number, such as `byron.logging.INFO`, or its name in any case. It is what `byron.logger.setLevel` used to be: that method is deprecated, see [`_deprecated_set_level`](_deprecated_set_level.md).

## Implementation

```python
def set_level(level: int | str) -> None:
    _set_threshold(logger, level.upper() if isinstance(level, str) else level)
```
