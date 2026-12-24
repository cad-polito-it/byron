# default

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

The callback of the command line (`byron` with no command): lists the checkpoints in the current directory, not recursively, with [`list_checkpoints`](list_checkpoints.md).

## Implementation

```python
@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        list_checkpoints(Path('.'), recursive=False)
```
