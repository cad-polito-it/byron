# OperatorPicker._observe_pull

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Observes one call of an operator, aborted or not, and trips its circuit breaker, but only if the operator has never given offspring: once it has worked, i.e., given offspring, its aborts are bad luck (e.g. a mutation that changes nothing at a low strength) and it is never quarantined. The global window counts only the calls of the operators that have given offspring since their last quarantine, since in Byron many operators can never apply to a grammar (e.g. the crossovers of macro bunches on a grammar without bunches) and would otherwise signal an outage at the start of every run. Used by `_observe_calls`.

## Pseudocode

```text
if n + pending ≥ ε: global.append(aborted)                         # (1)
t ← t + 1;  tries ← tries + 1;  window.append(aborted)             # (2)
if not aborted: streak ← 0;  pending ← pending + 1;  return       # (3)
streak ← streak + 1;  if calls > aborts: return               # (4)
too_many ← |window| ≥ min_abort_samples and mean(window) > max_abort_rate   # (5)
if streak ≥ max_consecutive_aborts or too_many: _quarantine(k)     # (6)
```

## Steps

1. Add the call to the global window, if the operator has given offspring.
2. Advance the clock of pulls, which measures the quarantines, count the try, and add the call to the abort window of the operator.
3. A call with offspring resets the streak and waits for its outcome in `update`.
4. An abort lengthens the streak; an operator that has given offspring at least once (its `stats` have more calls than aborts) is left alone from here on.
5. Judge the abort rate of the window once it holds at least `min_abort_samples` calls.
6. Quarantine the operator, which has never given offspring, after too many aborts in a row, or too high a rate. A probe after a quarantine keeps the streak, so one more abort quarantines the operator again.
