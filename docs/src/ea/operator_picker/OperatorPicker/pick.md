# OperatorPicker.pick

Method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Returns the genetic operator to call next. It first observes the call of the operator it returned last time, if any, so that aborts reach the circuit breakers in the order of the calls; then it selects an operator with `_select`. It draws one random number from `rrandom`, unless `_select` has no choice (22-Dec-2026). `simple_ea` calls it once per offspring call, `lambda_` times per generation.

## Pseudocode

```text
if last ≠ None: _observe_calls(last)            # (1)
last ← _select()                                # (2)
return arms[last].operator                      # (3)
```

## Steps

1. Observe the calls of the last operator picked since its snapshot: normally one, aborted or not.
2. Select the next operator, and remember it.
3. Return it.
