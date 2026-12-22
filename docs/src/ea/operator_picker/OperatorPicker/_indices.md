# OperatorPicker._indices

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Returns the discounted UCB index of each candidate, as a dict from the index of the operator to its index, ``mean + exploration * sqrt(ln(max(sum N, 2)) / N)``, where the sum is over the candidates. The candidates must have been tried: an operator not tried has no count. It was the first part of `_weights`, and `table` shows it too.

## Pseudocode

```text
(mean_k, N_k) ← _estimate(k) for k in C                                  # (1)
L ← ln max(Σ_C N_k, 2)                                                   # (1)
return {k: mean_k + exploration · sqrt(L / N_k)}                         # (2)
```

## Steps

1. Estimate the mean utility and the effective count of each candidate; the sum of the counts, at least 2, goes under the logarithm.
2. Add the exploration bonus to each mean.
