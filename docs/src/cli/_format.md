# _format

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `d4a1383`, 2026-12-20, version 0.8a2.dev0 (feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids) |
| Page written | 2026-12-24 |

## Overview

The callback of the option `--format` of [`export`](export.md): returns the format named by a prefix, in any case, of `src`, `forest` or `lgp` (e.g., `f` for `forest`). It raises `typer.BadParameter` if the prefix is empty or ambiguous.

## Implementation

```python
def _format(value: str) -> str:
    matches = [f for f in FORMATS if value and f.startswith(value.lower())]
    if len(matches) != 1:
        raise typer.BadParameter(f"{value!r}: expected one of {', '.join(FORMATS)}, or a prefix of one, e.g. 'f'")
    return matches[0]
```
