# OperatorPicker._select

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Selects the next operator, as an index. First the outage guard: when at least `global_max_abort_rate` of the last calls of the operators that have given offspring aborted, over at least `global_min_samples` calls, it logs a warning once and returns `fallback_arm` if there is one. During an outage with no fallback, the flattening of the working operators grows by 0.02 at each call (`_FLATTEN_STEP`, from none to all in 50 picks), and it goes back to 0 when the outage ends (22-Dec-2026). Then it draws the operator with `rrandom.weighted_choice`, with the probabilities of `_distribution`; a distribution of one operator, i.e., no choice, draws no random number (the distribution has been a method of its own since 22-Dec-2026, so that `table` can show it). Used by `pick`.

## Pseudocode

```text
outage ← |global| ≥ global_min_samples and mean(global) ≥ global_max_abort_rate   # (1)
if outage changed: log a warning (entering) or an info (leaving)                 # (1)
if outage: flatten ← min(1, flatten + 0.02)                                      # (2)
if not outage and it changed: flatten ← 0                                        # (2)
D ← _distribution()                                                              # (3)
if |D| = 1: return its only operator                                             # (4)
return a draw of D with the probabilities D                                      # (5)
```

## Steps

1. Detect an outage on the global window, and log the change of state: a warning with the abort count when an outage starts, an info message when it ends.
2. Let the flattening grow while the outage lasts, and reset it when the outage ends.
3. Ask `_distribution` for the probability of each operator: the fallback during an outage, the probe, the first operator not tried or the only candidate, with probability 1, or the softmax of `_weights`.
4. With no choice, no random number is drawn.
5. Draw the operator with `rrandom.weighted_choice`: the bandit biases the draw, it does not decide it.
