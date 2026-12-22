# OperatorPicker.init_to_json

Static method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Returns the arguments given to a picker, `operator_picker_init` of `simple_ea`, as JSON-able data: a copy where the `fallback_arm` operator is replaced by its `__name__`; the other arguments are numbers. `simple_ea` saves it in `ea_state['operator_picker_init']` at each generation, so that the table of the picker can be rebuilt, and a resumed run keeps the arguments, without the user giving them again. `None` gives an empty dict.

## Pseudocode

```text
data ← copy of init, or {}                                               # (1)
if data.fallback_arm ≠ None: data.fallback_arm ← its name                # (2)
return data                                                              # (3)
```

## Steps

1. Copy the arguments, so that the caller's dict is not changed.
2. Replace the fallback operator with its name.
3. Return the copy.
