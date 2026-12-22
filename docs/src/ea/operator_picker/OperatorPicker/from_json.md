# OperatorPicker.from_json

Method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Restores the state saved by `to_json` into a picker built with the same parameters. An operator missing from the state starts fresh; a saved operator that is no longer among those of the picker is ignored. `simple_ea` calls it when it resumes a run whose checkpoint has `ea_state['operator_picker']`; a checkpoint of the old `Estimator` gives a fresh picker.

## Pseudocode

```text
t ← data.t;  global ← data.global;  outage ← data.outage;  flatten ← data.flatten or 0   # (1)
last ← index of data.last among the operators, or None            # (2)
for arm in arms:                                                  # (3)
    if arm.operator.__name__ ∈ data.arms: restore its fields      # (3)
```

## Steps

1. Restore the clock, the global window and the state of the outage guard and its flattening (0 in a state saved before 22-Dec-2026).
2. Restore the last pick, by name.
3. Restore the state of each operator found in the data, the snapshot of its statistics included.
