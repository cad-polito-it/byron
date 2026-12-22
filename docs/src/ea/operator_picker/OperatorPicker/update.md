# OperatorPicker.update

Method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Resolves the outcomes of the calls of a generation. `simple_ea` calls it at the end of every generation, after the offspring are evaluated and before the checkpoint, since only then do the successes and failures of the calls show in the statistics (see `Individual.fitness`). A call with offspring that is neither a success nor a failure, e.g. because its parents were gone, is neutral.

## Pseudocode

```text
for k in arms: _observe_calls(k)                                     # (1)
for k, arm in arms:                                                  # (2)
    Δ ← arm.take_snapshot(successes, failures)                       # (2)
    if arm.pending = 0: continue                                     # (3)
    neutral ← max(0, arm.pending − Δsuccesses − Δfailures)           # (4)
    _observe_outcomes(k, Δfailures, neutral, Δsuccesses)             # (4)
    arm.pending ← 0                                                  # (5)
last ← None                                                          # (6)
```

## Steps

1. Observe the calls of every operator that are not observed yet: the last pick, and any call made outside the picker.
2. For each operator, read how many successes and failures were added since the last snapshot.
3. Drop them if no call of the operator is pending, e.g. because a quarantine cleared its pending calls.
4. Count the pending calls that are neither a success nor a failure as neutral, and add the batch to the discounted statistics with `_observe_outcomes`.
5. Mark the calls as resolved.
6. Forget the last pick, already observed.
