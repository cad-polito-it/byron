# operators_stats

Function.

| | |
| --- | --- |
| Source | `status.py` |
| Code last changed | `a4ff348`, 2026-12-20, version 0.8a2.dev0 (refactor(sys)!: rename operators_table to operators_stats) |
| Page written | 2026-12-24 |

## Overview

Prints the genetic operators and their statistics as a Rich table ([`_operators_table`](_operators_table.md)), to a given console or to a new one on standard output. It returns nothing, so that a notebook does not show the table twice, once printed and once as the value of the cell.

## Implementation

```python
def operators_stats(console: Console | None = None) -> None:
    # NOTE[CC]: was operators_table, which returned the table too, shown twice
    # in a notebook (20-dec-2026)
    (console or Console()).print(_operators_table())
```
