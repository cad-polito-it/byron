# _elapsed

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Formats the wall-clock time elapsed since `start`, a value of `perf_counter_ns`, as `H:MM:SS.ss`, cut to two decimals of a second. Used by [`_population_summary`](_population_summary.md) and [`_run_summary`](_run_summary.md).

## Implementation

```python
def _elapsed(start: int) -> str:
    # the padding makes the cut at two decimals safe for exact seconds
    e = str(timedelta(microseconds=(perf_counter_ns() - start) // 1000)) + '.000000'
    return e[: e.index('.') + 3]
```
