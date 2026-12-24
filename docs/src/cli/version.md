# version

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The command `byron version`: shows the version of Byron, with the codename and the date, and the copyright.

## Implementation

```python
@app.command('version')
def version() -> None:
    v, d = byron.__version__.rsplit('.', maxsplit=1)
    byron_logging._console.print(f'Byron v{v} "{byron.__codename__}" ({d} @ {byron.__date__})')
    byron_logging._console.print(byron.__copyright__)
```
