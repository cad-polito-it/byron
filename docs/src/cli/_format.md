# _format

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
