# Estimator.take

Method of `Estimator`, defined in `/src/byron/ea/estimator.py`.

## Overview

Returns the operator to apply next, drawn among the selectable ones with their current probabilities.

## Pseudocode

```text
name ← weighted_choice(names in probabilities, their probabilities)  # (1)
return self._operators[name].operator                                # (2)
```

## Steps

1. Draw an operator name with `rrandom.weighted_choice`.
2. Return the operator function.
