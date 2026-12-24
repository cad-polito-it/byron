# _fail

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Logs an error and leaves the command with exit status 1 (`typer.Exit`). Used by every command of the command line. It never returns, in spite of the annotation.

## Implementation

```python
def _fail(message: str) -> None:
    byron_logging.error("%s", message)
    raise typer.Exit(code=1)
```
