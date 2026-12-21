# OperatorPicker._observe_calls

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Observes the calls of one operator since its last snapshot of `calls` and `aborts`, and passes each to `_observe_pull`. After a `pick` there is normally one call; with more, e.g. made outside the picker, their order is lost, and the calls with offspring are observed before the aborts. Used by `pick` and `update`.

## Pseudocode

```text
Δ ← arms[k].take_snapshot(calls, aborts)             # (1)
aborts ← min(Δaborts, Δcalls)                        # (1)
repeat Δcalls − aborts times: _observe_pull(k, no)   # (2)
repeat aborts times: _observe_pull(k, yes)           # (3)
```

## Steps

1. Read the new calls and aborts; there cannot be more aborts than calls.
2. Observe the calls that gave offspring.
3. Observe the aborts.
