# OperatorPicker.from_saved

Class method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Builds a picker from what `simple_ea` saved in the population: the arguments, as given by `init_to_json`, and the state, as given by `to_json`. `Population.picker_stats` uses it to show the table of a finished run, or of a loaded checkpoint.

## Pseudocode

```text
picker ← OperatorPicker(operators, **init_from_json(operators, init))    # (1)
picker.from_json(state)                                                  # (2)
return picker                                                            # (3)
```

## Steps

1. Create the picker with the saved arguments.
2. Restore its state.
3. Return it.
