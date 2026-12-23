# OperatorPicker._quarantine

> **OUTDATED:** the code changed after this note was written. Run `/describe-function OperatorPicker._quarantine` to update it.

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Quarantines an operator for `cooldown_steps · backoff_multiplier ^ strike` pulls, at most `max_cooldown_steps`, where `strike` counts its previous quarantines and never resets. It clears the utility statistics of the operator, its pending calls and its abort window, so that a repaired operator starts from a clean slate, but keeps the streak: like a half-open circuit breaker, one more abort after the release quarantines it again, for longer. Used by `_observe_pull`.

## Pseudocode

```text
cooldown ← cooldown_steps · backoff_multiplier ^ strike   (∞ on overflow)   # (1)
cooldown ← ceil(min(cooldown, max_cooldown_steps))                          # (1)
until ← t + cooldown;  strike ← strike + 1                                  # (2)
n, s, hist, pending, tries ← 0, 0, [0, 0, 0], 0, 0;  window.clear()        # (3)
log at DEBUG                                                                # (4)
```

## Steps

1. Compute the cooldown with exponential backoff, capped; a power too large for a float counts as infinite, then capped.
2. Set the pull at which the quarantine ends, and count the strike.
3. Clear the statistics, the pending calls (whose outcomes `update` then drops), the tries (so that the operator is probed first once released) and the abort window; the streak stays.
4. Log the quarantine, with its length and the strike.
