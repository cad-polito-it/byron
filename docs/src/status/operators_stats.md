# operators_stats

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 20-Dec-2026 22:14:28 |
| **Commit** | [`a4ff348`](https://github.com/cad-polito-it/byron/commit/a4ff348f6fafe8fc1ee5df13a7a73a3aff9fcbe3) *refactor(sys)!: rename operators_table to operators_stats* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

Prints the genetic operators and their statistics as a Rich table ([`_operators_table`](_operators_table.md)), to a given console or to a new one on standard output. It returns nothing, so that a notebook does not show the table twice, once printed and once as the value of the cell.

## Implementation

```python
def operators_stats(console: Console | None = None) -> None:
    # NOTE[GX]: was operators_table, which returned the table too, shown twice
    # in a notebook (20-dec-2026)
    (console or Console()).print(_operators_table())
```
