# OperatorPicker.__init__

Method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Sets up the dynamic outcome bandit (DMAB) that picks the genetic operators of `simple_ea`, which creates it at the start of a run with `population.operators` and the keyword arguments of `operator_picker_init`. Each operator is an arm with a circuit breaker (safety layer) and discounted UCB statistics (adaptation layer); see the class docstring and `docs/evolution.md`. The arguments are checked by `assert`s, so in paranoia mode only. The defaults were chosen on onemax-like runs (about 30 operators, `lambda_=20`), where many operators can never apply to the grammar: `max_consecutive_aborts=3` and `backoff_multiplier=4` cut the calls wasted on them from 42% to 28% of a 30-generation run, against 93% with the `Estimator` it replaced.

## Pseudocode

```text
assert operators ≠ ∅, |utilities| = 3, 0 < gamma ≤ 1, exploration ≥ 0, temperature > 0, …      # (1)
store the parameters; backoff_multiplier as a float                          # (2)
fallback ← index of fallback_arm in operators, or None                       # (3)
arms ← [_Arm(o, deque(maxlen=abort_window)) for o in operators]              # (4)
for arm in arms: arm.take_snapshot(calls, aborts, successes, failures)       # (5)
global ← deque(maxlen=global_window); t ← 0; last ← None; outage ← False     # (6)
```

## Steps

1. Check the arguments: at least one operator; three utilities, for failure, neutral and success; `gamma` in (0, 1]; a non-negative `exploration`; a positive `temperature`; positive integers for the streak, the window, its minimum and the first cooldown; `min_abort_samples ≤ abort_window`; `cooldown_steps ≤ max_cooldown_steps`; `backoff_multiplier ≥ 1`; `1 ≤ global_min_samples ≤ global_window`; both abort rates in (0, 1]; a `fallback_arm` among the operators.
2. Store the parameters. The multiplier becomes a float, so that a huge power raises `OverflowError` (caught in `_quarantine`) instead of growing as an integer.
3. Map the fallback operator, if any, to its index.
4. Create one `_Arm` per operator, in the given order, with an abort window of `abort_window` calls. Two operators with the same `__name__` share one entry in the JSON state (M8).
5. Take a first snapshot of the statistics, so that only the calls made from now on are observed.
6. Start the global abort window empty, the clock of pulls at 0, with no pending pick and no outage.
