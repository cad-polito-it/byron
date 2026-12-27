# _outlier_threshold

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/problems.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/problems.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | not committed yet |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Returns the time above which an evaluation is unusually slow: the median plus three standard deviations of the logarithm of the times, with the standard deviation estimated from the median absolute deviation (MAD), which a few huge times do not inflate. It is not the 95% confidence interval of the statistics, which is about the mean, and shrinks as the evaluations grow. Returns `None` with fewer than 10 times, or if the MAD is zero.

## Pseudocode

```text
if fewer than 10 times: return ∅                   # [1]
m ← median(log t); mad ← median(|log t − m|)       # [2]
return exp(m + 3 · 1.4826 · mad), or ∅ if mad = 0  # [3]
```

## Implementation

```python
def _outlier_threshold(times: Sequence[float]) -> float | None:
    # NOTE[GX]: not the 95% confidence interval, which is about the mean and
    # shrinks as the evaluations grow (27-dec-2026)
    # [step 1]
    if len(times) < _MIN_TIMES:
        return None
    # [step 2]
    logs = [math.log(max(t, 1e-9)) for t in times]
    median = statistics.median(logs)
    mad = statistics.median(abs(v - median) for v in logs)
    # 1.4826 turns the MAD of a normal distribution into its deviation
    # [step 3]
    return math.exp(median + 3 * 1.4826 * mad) if mad > 0 else None
```
