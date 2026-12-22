# OperatorPicker._estimate

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Returns the mean utility and the effective count that the UCB index of `_select` uses for an operator already tried. An operator whose calls all aborted has no evidence of utility: it gets the lowest utility and its number of calls, so that it is retried less and less often until its circuit breaker trips. An operator whose offspring are all pending gets the highest utility, so that it is not passed over before its outcomes are known.

## Pseudocode

```text
if n + pending < ε: return (min(utilities), tries)       # (1)
if n < ε: return (max(utilities), pending)               # (2)
return (s / n, n + pending)                              # (3)
```

## Steps

1. Only aborts since the last quarantine: the lowest utility, with the number of calls as the count (at least 1, since the operator was tried).
2. Offspring, but none resolved yet: the most optimistic mean, with the pending calls as the count.
3. Otherwise: the discounted mean utility, with the pending calls added to the discounted count.
