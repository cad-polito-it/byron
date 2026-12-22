# operators_log

Function, defined in `src/byron/sys.py`.

## Overview

Logs, at INFO level, the built-in genetic operators with their kind and statistics, sorted by number of parents (initializers first) and then by name. Operators with 0 or more than 2 parents have no kind label and raise `KeyError`. It was `log_operators` until 22-Dec-2026, renamed to go with `operators_stats`.

## Pseudocode

```text
ops ← sorted(get_operators(), key = (num_parents or −1, name))      # (1)
kind ← {None: 'init', 1: 'mut', 2: 'xover'}                         # (2)
log info 'GENETIC OPERATORS'                                        # (3)
for op in ops: log info name + ' (' + kind[op.num_parents] + ')', padded with dots, + stats  # (3)
```

## Steps

1. Sort the operators, treating initializers as having −1 parents.
2. Map the number of parents to a short label.
3. Log a title, then one line per operator with its name and kind padded with dots to 50 characters, and its statistics.
