# _Arm.take_snapshot

Method of `_Arm`, the private record of one operator in `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Reads the named counters of the operator's `Statistics` (`calls`, `aborts`, `successes`, `failures`), stores them as the new snapshot, and returns how much each grew since the previous one. A counter that went down, e.g. because `simple_ea` or a test reset the statistics, counts as no growth. Used by `OperatorPicker.__init__`, `_observe_calls` and `update`.

## Pseudocode

```text
for key in counters:                                  # (1)
    value ← operator.stats.<key>                      # (1)
    deltas[key] ← max(0, value − seen[key] or 0)      # (2)
    seen[key] ← value                                 # (3)
return deltas                                         # (4)
```

## Steps

1. Read each counter from the global statistics of the operator.
2. Compute its growth since the last snapshot, never negative; a counter never seen counts from 0.
3. Store the current value as the new snapshot.
4. Return the growths, by counter name.
