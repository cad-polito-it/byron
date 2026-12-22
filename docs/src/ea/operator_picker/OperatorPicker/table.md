# OperatorPicker.table

Method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Builds the Rich table of the internal status of the picker, which `Population.picker_stats` prints: one row per operator, in the order of the picker, with its probability of being picked next (the one `_select` would use, flattening of an outage included) and its UCB index. The index is a dash for the operators in quarantine or not tried yet, which have none. Operators that cannot be picked, probability 0, e.g., those in quarantine, are left out, unless `inactive` is true: then their rows are shown, dimmed.

## Pseudocode

```text
D ← _distribution()                                                      # (1)
T ← tried operators, not in quarantine                                   # (2)
I ← _indices(T)                                                          # (2)
table ← columns Operator, Probability, Index                             # (3)
for k, arm in arms:                                                      # (4)
    skip the arm if D[k] = 0 and not inactive
    add row (name, D[k] as 'x.x%', I[k] as 'x.xxx' or '–')
    dim the row if D[k] = 0
return table                                                             # (5)
```

## Steps

1. Get the probabilities of the next pick.
2. Compute the index of the operators that have one.
3. Create the table, titled "Operator Picker", with the style of the other statistics tables.
4. One row per active operator, and per inactive one if `inactive` is true.
5. Return the table.
