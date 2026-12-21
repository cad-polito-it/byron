# EvaluatorABC.stats

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Prints the statistics of the evaluator as a Rich table (`_stats_table`): the evaluated individuals, the failures, and the mean time of an evaluation with its bootstrapped 95% confidence interval. It returns nothing, so that a notebook does not show the table twice, as `byron.sys.operators_stats` does. Only the evaluators that record their evaluations have any (for now, `ParallelScriptEvaluator`), and the statistics are not saved in checkpoints. Each call resamples anew, from a generator of the evaluator that never touches Randy (see `_time_interval`). Added on 21-Dec-2026.

## Pseudocode

```text
(console or Console()).print(_stats_table())  # (1)
```

## Steps

1. Print the table on `console`, or on a new console on standard output.
