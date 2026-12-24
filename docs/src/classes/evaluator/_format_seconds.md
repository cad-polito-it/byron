# _format_seconds

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`9cb168e`](https://github.com/cad-polito-it/byron/commit/9cb168ea1c7a260c4056acc5e5a5473ba89432d7) *feat(evaluator): add evaluation statistics with a fitness and a time table* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Formats a time with two decimals in the largest unit (`h`, `min`, `s`, `ms`, `µs`, `ns`) in which it is at least one, e.g. `'13.50 ms'`. Used by the time table of [`EvaluatorABC`](EvaluatorABC.md).

## Pseudocode

```text
for (unit, size) in (h, min, s, ms, µs):          # [1]
    if |seconds| ≥ size: return seconds/size, unit   # [1]
return seconds in ns                              # [2]
```

## Implementation

```python
def _format_seconds(seconds: float) -> str:
    # [step 1]
    # from the largest unit down: the first that fits
    for unit, size in (('h', 3600.0), ('min', 60.0), ('s', 1.0), ('ms', 1e-3), ('µs', 1e-6)):
        if abs(seconds) >= size:
            return f'{seconds / size:.2f} {unit}'
    # [step 2]
    # smaller than a microsecond
    return f'{seconds / 1e-9:.2f} ns'
```
