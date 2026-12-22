# operators_stats

Function, defined in `src/byron/sys.py`.

## Overview

Prints the built-in genetic operators with their statistics as a `rich` table, built by `_operators_table`: the alternative to `operators_log`, which logs one line per operator. It goes to the given console, or to a new one on standard output. It returns nothing, so that a notebook shows the table once, not also as the value of the cell. Added on 20-Dec-2026, replacing `operators_table`, which returned the table too.

## Pseudocode

```text
(console or Console()).print(_operators_table())   # (1)
```

## Steps

1. Build the table and print it on the console, or on a new one.
