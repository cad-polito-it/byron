# EvaluatorABC.time_stats

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Prints the statistics of the evaluation times: the total, the mean, the median and the bootstrapped 95% confidence interval of the mean as a Rich table (`_time_table`). It returns nothing, so that a notebook does not show the table twice, as `byron.sys.operators_stats` does. Each call resamples anew, from a generator of the evaluator that never touches Randy (see `_time_interval`). Added on 21-Dec-2026.

## Pseudocode

```text
(console or Console()).print(_time_table())  # (1)
```

## Steps

1. Print the table on `console`, or on a new console on standard output.
