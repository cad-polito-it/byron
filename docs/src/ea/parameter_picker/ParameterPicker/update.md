# ParameterPicker.update

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

Observes the generation that ends, to adapt the values. `simple_ea` calls it at the end of every generation, after the operator picker and before the checkpoint, with the number of operator calls it took to make `lambda_` of them work, how many of them aborted, and how many succeeded, i.e., gave an offspring better than all its parents (all 0 for generation 0, and by default). It keeps the three counts, as the `calls`, `aborts` and `successes` attributes, which are not part of the state; since `lambda_` counts the calls that work, the aborted calls would otherwise be lost. Then it adapts `strength` with the 1/5 success rule, measured over the last `ERA` generations (10; since 22-Dec-2026, before it judged each generation alone): it keeps the successes and the `lambda_` of each generation in a deque of at most `ERA` elements, and only when it is full compares the overall rate with 1/5. Above 1/5 the strength is multiplied by 1.05, up to 0.999; below it is divided by 1.05, down to 0.001 (since 22-Dec-2026, before 1.1 and (0, 1]); at exactly 1/5 it stays. Since the deque is a sliding window, once full it adapts at every generation. A generation with no calls gives no evidence and is not counted. The deque is not part of the state: a resumed run measures a new era. The other values are constants.

## Pseudocode

```text
calls, aborts, successes ← calls, aborts, successes     # (1)
if calls = 0: return                                    # (2)
append (successes, lambda_) to the era                  # (3)
if len(era) < ERA: return                               # (4)
rate ← Σ successes / Σ lambda_  over the era            # (5)
if rate > 1/5: strength ← min(0.999, strength · 1.05)    # (6)
elif rate < 1/5: strength ← max(0.001, strength / 1.05)  # (7)
```

## Steps

1. Keep the operator calls, the aborts and the successes of the generation, replacing those of the last one.
2. Without calls, e.g., generation 0, there is nothing to judge.
3. Remember the generation in the era, a deque that drops its oldest element beyond `ERA`; a success is counted once per call, however many offspring it gave.
4. Until the era is full there is not enough evidence.
5. The rate of successful calls among the calls that worked in the last `ERA` generations.
6. More successes than a fifth: the search is going well, so mutate harder, within the limit of 0.999.
7. Fewer: mutate more gently, down to the limit of 0.001.
