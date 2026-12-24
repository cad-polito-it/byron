# main

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

The entry point of the command `byron`: runs the Typer application `app`.

## Implementation

```python
def main() -> None:
    app()
```
