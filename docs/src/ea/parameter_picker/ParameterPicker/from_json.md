# ParameterPicker.from_json

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

Sets the values given and keeps the others, after checking them in paranoia mode: only the four known names, `mu` and `lambda_` positive integers, `strength` in (0, 1] (the range Randy accepts), and `tournament_size` at least 1. `__init__` sets all four through it. When resuming, `simple_ea` passes the saved values updated with those of `parameter_picker_init`, so that the values given to the call replace the saved ones, as with `population_extra_parameters` (L34).

## Pseudocode

```text
assert keys(data) ⊆ {mu, lambda_, strength, tournament_size}     # (1)
new ← values | data                                              # (2)
assert new.mu, new.lambda_ are integers ≥ 1                      # (3)
assert 0 < new.strength ≤ 1;  assert new.tournament_size ≥ 1     # (3)
values ← new                                                     # (4)
```

## Steps

1. Reject unknown names, e.g. `temperature`, which was an argument of `simple_ea` before 21-Dec-2026.
2. Merge the data into the current values.
3. Check the merged values.
4. Keep them.
