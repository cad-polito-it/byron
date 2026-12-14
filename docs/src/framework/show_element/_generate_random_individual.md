# _generate_random_individual

Private function, defined in `/src/byron/framework/show_element.py`.

## Overview

Generates one random individual from a frame or macro with a given seed, leaving the global random generator as it was, so that showing an element does not affect a run. With a recursive grammar it may overflow the stack (known bug H1).

## Pseudocode

```text
saved ← rrandom.state                                       # (1)
rrandom.seed(seed)                                          # (1)
R ← []                                                      # (2)
while R = ∅: R ← random_individual(frame)                   # (2)
rrandom.state ← saved                                       # (3)
return R[0]                                                 # (4)
```

## Steps

1. Save the state of `rrandom` and reseed it.
2. Call the `random_individual` operator until it returns an individual. It is called positionally, so the frame is recorded as the parent of the individual (known bug M9); this does not matter here, since the individual is never evaluated. The call also counts in the statistics of the operator.
3. Restore the state of `rrandom`.
4. Return the individual.
