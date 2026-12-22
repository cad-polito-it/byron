# Population.picker_stats

Method of `Population`, defined in `src/byron/classes/population.py`. Added on 22-Dec-2026.

## Overview

Prints the internal status of the operator picker as a Rich table, one row per active operator (also the inactive ones, dimmed, with `inactive=True`), with its probability of being picked next and its UCB index (see `OperatorPicker.table`). The picker lives inside `simple_ea`, so it is rebuilt from what the EA saves in `ea_state`, the state (`operator_picker`) and the arguments (`operator_picker_init`): it works on the population returned by `simple_ea` and on one loaded from a checkpoint. The operators are those found, by name, among `get_operators()`. It returns nothing, so that a notebook does not show the table twice. Without a saved state, e.g., before any run, it logs a warning and prints nothing.

## Pseudocode

```text
if ea_state.operator_picker is empty: warn; return                       # (1)
operators ← [get_operators()[name] for name in the saved arms]           # (2)
picker ← OperatorPicker.from_saved(operators, ea_state.operator_picker_init, ea_state.operator_picker)  # (3)
print picker.table(inactive) on the console, or a new one                # (4)
```

## Steps

1. Warn that the population was not evolved by `simple_ea` if there is no saved state.
2. Find the operators by the names saved in the state, ignoring the unknown ones.
3. Rebuild the picker.
4. Print its table.
