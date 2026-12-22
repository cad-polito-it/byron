# EvaluatorABC.fitness_stats

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Prints the statistics of the fitness values: the evaluations, the failures, and the minimum, the maximum, the mean and the median of the fitness as a Rich table (`_fitness_table`). It returns nothing, so that a notebook does not show the table twice, as `byron.sys.operators_stats` does. Only the evaluators that record their evaluations have any (for now, `PythonEvaluator` and `ParallelScriptEvaluator`). Added on 21-Dec-2026.

## Pseudocode

```text
(console or Console()).print(_fitness_table())  # (1)
```

## Steps

1. Print the table on `console`, or on a new console on standard output.
