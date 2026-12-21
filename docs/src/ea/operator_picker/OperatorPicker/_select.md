# OperatorPicker._select

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Selects the next operator, as an index. First the outage guard: when at least `global_max_abort_rate` of the last calls of the operators that have given offspring aborted, over at least `global_min_samples` calls, it logs a warning once and returns `fallback_arm` if there is one. Then, among the operators not in quarantine, the first not tried since its last quarantine; with all of them quarantined, the one released first; otherwise the highest discounted UCB index, computed with `_estimate`. Ties go to the first operator, so no random number is drawn. Used by `pick`.

## Pseudocode

```text
outage ← |global| ≥ global_min_samples and mean(global) ≥ global_max_abort_rate   # (1)
if outage changed: log a warning (entering) or an info (leaving)                 # (1)
if outage and fallback ≠ None: return fallback                                   # (2)
C ← [k | t ≥ arms[k].until]                                                      # (3)
if C = ∅: return argmin_k arms[k].until                                          # (3)
for k in C: if arms[k].tries = 0: return k                                       # (4)
(mean_k, N_k) ← _estimate(k) for k in C                                          # (5)
L ← ln max(Σ_C N_k, 2)                                                           # (5)
return argmax_C mean_k + exploration · sqrt(L / N_k)    (first of ties)          # (6)
```

## Steps

1. Detect an outage on the global window, and log the change of state: a warning with the abort count when an outage starts, an info message when it ends.
2. During an outage, route to the fallback operator, if one was given; otherwise go on as usual.
3. The candidates are the operators whose quarantine is over. If there are none, probe the operator whose quarantine ends first (the first of them on a tie).
4. Probe first a candidate not tried since its last quarantine, in the order of the operators.
5. Estimate the mean utility and the effective count of each candidate; the sum of the counts, at least 2, goes under the logarithm. The pending calls count, so that the picks of one generation are spread rather than repeated.
6. Return the candidate with the highest index, the first one on a tie.
