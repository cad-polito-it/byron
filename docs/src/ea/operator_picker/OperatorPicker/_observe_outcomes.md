# OperatorPicker._observe_outcomes

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Adds a batch of resolved outcomes of one operator (failures, neutral calls and successes) to its discounted statistics: the count `n`, the utility sum `s` and the histogram `hist`. Each observation discounts the previous statistics by `gamma`; since the order of the outcomes within a generation is not known, a batch of m outcomes counts as m observations, each at the mean of the batch, which is the expectation over all their orderings and needs no random numbers. Used by `update`.

## Pseudocode

```text
m ← failures + neutral + successes;  if m = 0: return              # (1)
decay ← gamma ^ m                                                  # (2)
weight ← m if gamma = 1 else (1 − decay) / (1 − gamma)             # (2)
f ← (failures, neutral, successes) / m                             # (3)
n ← decay · n + weight                                             # (4)
s ← decay · s + weight · Σ utilities · f                           # (4)
hist ← decay · hist + weight · f                                   # (4)
```

## Steps

1. Do nothing for an empty batch.
2. The old statistics decay by `gamma` once per outcome; the new outcomes weigh the sum of the geometric series `1 + gamma + … + gamma^(m−1)`, which is m without discount.
3. The fractions of the three outcomes in the batch.
4. Update the count, the utility sum (with the utilities of failure, neutral and success) and the histogram.
