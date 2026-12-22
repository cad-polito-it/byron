# OperatorPicker.init_from_json

Static method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Returns the arguments saved by `init_to_json`, ready for `OperatorPicker(operators, **init)`: the name of `fallback_arm` becomes its operator again, among `operators`; if the operator is not there anymore the argument is dropped.

## Pseudocode

```text
init ← copy of data                                                      # (1)
if fallback_arm ∈ init: look its name up among operators                 # (2)
    keep it if found, drop it otherwise                                  # (2)
return init                                                              # (3)
```

## Steps

1. Copy the data.
2. Map the name of the fallback to its operator.
3. Return the arguments.
