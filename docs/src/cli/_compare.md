# _compare

Function, defined in `src/byron/cli.py`.

## Overview

Compares two fitness values for sorting, best first: −1 if the first is better (`>`), 1 if the second is, 0 otherwise; a missing fitness (None) comes after any other. Using the comparison of the fitness itself ranks reversed and lexicographic fitnesses right.

## Pseudocode

```text
if a is None or b is None: return (a is None) − (b is None)    # (1)
return −1 if a > b else 1 if b > a else 0                       # (2)
```

## Steps

1. Put a missing fitness last; two missing ones are equal.
2. Otherwise the better one comes first.
