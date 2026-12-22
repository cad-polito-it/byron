# ParameterPicker.from_json

Method of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

Sets the values given and keeps the others, after canonicalizing their names (`μ` and `λ` are aliases of `mu` and `lambda_`, see `canonical`) and checking them in paranoia mode: only the five known names, `mu` and `lambda_` positive integers, `strength` in (0, 1] (the range Randy accepts), and `tournament_size` at least 1, and `max_generation` a non-negative integer (a negative one is an error) or `None`. `__init__` sets all five through it. When resuming, `simple_ea` passes the saved values updated with those of `parameters`, so that the values given to the call replace the saved ones, as with `population_extra_parameters` (L34).

## Pseudocode

```text
data ← canonical(data)                                           # (1)
assert keys(data) ⊆ {mu, lambda_, strength, tournament_size,        # (2)
                        max_generation}
new ← values | data                                              # (3)
assert new.mu, new.lambda_ are integers ≥ 1                      # (4)
assert 0 < new.strength ≤ 1;  assert new.tournament_size ≥ 1     # (4)
assert new.max_generation is None or an integer ≥ 0              # (4)
values ← new                                                     # (5)
```

## Steps

1. Give the names their canonical form, with `canonical`: it raises `TypeError` if a value is given twice, e.g., as both `mu` and `μ`.
2. Reject unknown names, e.g. `temperature`, which was an argument of `simple_ea` before 21-Dec-2026.
3. Merge the data into the current values.
4. Check the merged values.
5. Keep them.
