# _elapsed

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Formats the time elapsed since `start` (a pair of nanosecond counters, wall time and process time) for the log of [`simple_ea`](simple_ea.md): the wall time, optionally the time per step (`steps`) and optionally the process time of Byron (`process`). The fields are joined by `/`; durations are cut to two decimals of a second.

## Pseudocode

```text
end ← (perf_counter, process_time)                                 # [1]
data ← [⌛ wall time since start]                                  # [2]
if steps: data += [🏃 that time / steps]                           # [3]
if process: data += [🕙 process time since start]                  # [4]
return ' / '.join(data)                                            # [5]
```

## Implementation

```python
def _elapsed(start: Sequence[int], *, process: bool = False, steps: int = 0) -> str:
    data = list()
    # [step 1]
    # the order is reversed: end[0] is the wall time, end[1] the process time
    end = [process_time_ns(), perf_counter_ns()][::-1]
    # [step 2]
    # the padding makes the cut at two decimals safe for exact seconds
    e = str(timedelta(microseconds=(end[0] - start[0]) // 1e3)) + '.0000000000'
    s = e[: e.index('.') + 3] + ' [t]'
    data.append('⌛ ' + s)
    # [step 3]
    if steps:
        e = str(timedelta(microseconds=(end[0] - start[0]) // 1e3 // steps)) + '.0000000000'
        s = e[: e.index('.') + 3]
        data.append('🏃 ' + s)
    # [step 4]
    if process:
        e = str(timedelta(microseconds=(end[1] - start[1]) // 1e3)) + '.0000000000'
        s = e[: e.index('.') + 3] + ' [byron]'
        data.append('🕙  ' + s)
    # [step 5]
    return ' / '.join(data)
```
