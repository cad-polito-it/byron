# EvaluatorABC._time_interval

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Returns the mean time of the recorded evaluations and its 95% confidence interval, bootstrapped with `scipy.stats.bootstrap`, as `(mean, low, high)` in seconds; `None` with fewer than two evaluations, or without scipy. The resamples come from a NumPy generator owned by the evaluator, seeded with `_STATS_SEED` at the first call and kept afterwards: two calls resample differently, the whole sequence of calls is reproducible, and Randy (`byron.rrandom`) is never touched, so asking for statistics never changes a run. This is a deliberate exception to the rule that every draw goes through Randy: the draws only report and never reach the EA. Added on 21-Dec-2026.

## Pseudocode

```text
if |times| < 2 or scipy is missing: return None              # (1)
mean ← Σ times / |times|                                     # (2)
if min(times) = max(times): return (mean, mean, mean)        # (3)
if rng is None: rng ← numpy.random.default_rng(_STATS_SEED)  # (4)
for method in ('BCa', 'percentile'):                         # (5)
    (low, high) ← bootstrap(times, mean, 95%, method, rng)   # (5) warnings silenced
    if low and high are not NaN: break                       # (5)
return (mean, low, high)                                     # (6)
```

## Steps

1. With fewer than two times, or without scipy (`scipy_available`), there is no interval.
2. Compute the mean of the times.
3. If all the times are equal, the data are degenerate (scipy warns and returns NaN): the interval is the mean itself.
4. At the first call, create the generator of the instance from `_STATS_SEED`; later calls keep advancing it.
5. Bootstrap the mean with the BCa method, in batches of 1000 resamples, which bound the memory of its jackknife on long runs; its warnings are silenced. If BCa still gives NaN, fall back to the percentile method.
6. Return the mean and the bounds as floats.
