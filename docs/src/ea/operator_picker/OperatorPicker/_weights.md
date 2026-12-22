# OperatorPicker._weights

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Returns the probability of each candidate operator to be picked, as a dict from the index of the operator to its probability; they sum to 1. It draws no random number, so it can be inspected and tested. The probabilities are the softmax, at `temperature`, of the discounted UCB indices computed with `_indices` (until 22-Dec-2026 inline): the lower the temperature, the more the best operator is preferred. During an outage, the candidates that have given offspring are then flattened toward uniform, by the fraction `flatten` that `_select` slowly raises: their total probability is kept, while the candidates that have never given offspring keep their own. Used by `_select`.

## Pseudocode

```text
index ← _indices(C)                                                      # (1)
p_k ← exp((index_k − max index) / temperature) / Σ                       # (2)
W ← [k ∈ C | the operator has given offspring]                           # (3)
for k in W: p_k ← (1 − flatten) · p_k + flatten · (Σ_W p) / |W|          # (3)
return p                                                                 # (4)
```

## Steps

1. Compute the index of each candidate with `_indices`; the pending calls count, so that the picks of one generation are spread rather than repeated.
2. Turn the indices into probabilities with a softmax; the maximum is subtracted first, so that the exponentials cannot overflow.
3. With `flatten` above 0 and at least one working candidate, mix the probabilities of the working candidates with their mean, which keeps their total; the others are untouched.
4. Return the probabilities.
