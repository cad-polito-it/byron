# FitnessLog.__str__

Method of `FitnessLog`, defined in `/src/byron/fitness_log.py`.

## Overview

Shows all the entries of the log, one `(time, value)` pair per line, between brackets.

## Pseudocode

```text
return '[' + join('(' + d + ', ' + v + ')' for (d, v) in log, ',\n ') + ']'  # (1)
```

## Steps

1. Format each entry and join them, one per line.
