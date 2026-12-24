# _Arm

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/operator_picker.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/operator_picker.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A dataclass that holds the state of one operator in an [`OperatorPicker`](OperatorPicker.md). `n`, `s` and `hist` are the discounted count, utility sum and histogram (failure, neutral, success) of the resolved non-abort calls; `pending` counts the non-abort calls whose outcome is not known yet; `tries` counts the calls since the last quarantine, aborts included. `streak`, `window`, `until` and `strike` are the circuit breaker: consecutive aborts, the last calls (true for an abort), the pull at which the quarantine ends, and the number of quarantines so far. `seen` is the last snapshot of the statistics of the operator. Its fields are saved by `OperatorPicker.to_json`.

## working

A property. True once the operator has given offspring, i.e., its calls are more than its aborts; such an operator is never quarantined.

```python
@property
def working(self) -> bool:
    return self.operator.stats.calls > self.operator.stats.aborts
```

## take\_snapshot

Updates the snapshot of the given counters of the operator's `stats` and returns their deltas since the previous snapshot. Used by [`OperatorPicker`](OperatorPicker.md) to observe the calls and the outcomes.

### Pseudocode

```text
deltas ← {}                                                    # [1]
for key ∈ counters:                                            # [2]
    value ← stats.key                                          # [2]
    deltas[key] ← max(0, value − seen[key])                    # [3]
    seen[key] ← value                                          # [4]
return deltas                                                  # [5]
```

### Implementation

```python
def take_snapshot(self, *counters: str) -> dict[str, int]:
    # [step 1]
    deltas = dict()
    for key in counters:
        # [step 2]
        value = getattr(self.operator.stats, key)
        # [step 3]
        # a reset of the statistics leaves nothing to observe
        deltas[key] = max(0, value - self.seen.get(key, 0))
        # [step 4]
        self.seen[key] = value
    # [step 5]
    return deltas
```
