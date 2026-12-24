# _fail

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

Logs an error and leaves the command with exit status 1 (`typer.Exit`). Used by every command of the command line. It never returns, in spite of the annotation.

## Implementation

```python
def _fail(message: str) -> None:
    byron_logging.error("%s", message)
    raise typer.Exit(code=1)
```
