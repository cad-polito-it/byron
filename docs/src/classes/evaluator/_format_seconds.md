# _format_seconds

Private function, defined in `src/byron/classes/evaluator.py`.

## Overview

Formats a time in seconds with two decimals, in the largest unit in which it is at least one: hours (`h`), minutes (`min`), seconds (`s`), milliseconds (`ms`), microseconds (`µs`), or nanoseconds (`ns`) for what is smaller, e.g., `2.41 µs`, `13.50 ms`, `1.25 s`. Used by `EvaluatorABC._time_table`. Added on 21-Dec-2026.

## Pseudocode

```text
for (unit, size) in [(h, 3600), (min, 60), (s, 1), (ms, 1e-3), (µs, 1e-6)]:  # (1)
    if |t| ≥ size: return '<t / size, 2 decimals> <unit>'                    # (1)
return '<t / 1e-9, 2 decimals> ns'                                           # (2)
```

## Steps

1. From the largest unit to the smallest, take the first in which the time is at least one, and show the time in it.
2. Otherwise, show the time in nanoseconds.
