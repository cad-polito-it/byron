# default

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The callback of the command line (`byron` with no command): lists the files that Byron handles in the current directory, with [`list_files`](list_files.md).

## Implementation

```python
@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        list_files(*_TYPES)
```
