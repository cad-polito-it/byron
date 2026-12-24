# version

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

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
