# EvaluatorABC._fitness_table

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Builds the table of the fitness statistics for `fitness_stats`, in the style of the table of the genetic operators (`src/byron/sys.py`): titled with the name of the evaluator and `Fitness`, never wrapped, with one row and the columns *Total* (the evaluations), *Failed* (red above 99% of the evaluations, dark yellow above 10%), *Min*, *Max*, *Mean* and *Median*, the minimum, the maximum and the median as they are (general format), the mean with two decimals. The last four are those of the fitness values of the evaluations that did not fail (see `_record_evaluation`), the first component for a vector. A missing value is a dash; a row with no evaluations is dimmed. Added on 21-Dec-2026.

## Pseudocode

```text
n ← |times|                                                  # (1)
table ← Table('<self>: Fitness', Total, Failed, Min, Max, Mean, Median)  # (1)
failed ← f colored, if n > 0, else '–'                       # (2)
if fitness values V ≠ ∅: min, max, mean, median ← min(V), max(V), mean(V), median(V)  # (3)
else: min, max, mean, median ← '–', '–', '–', '–'            # (3)
table += [n, failed, min, max, mean, median], dim if n = 0           # (4)
return table                                                 # (5)
```

## Steps

1. Count the evaluations and create the table, with square borders and the columns justified to the right and never wrapped.
2. Format the failures as a count, red if they are above 99% of the evaluations and dark yellow above 10%.
3. Take the minimum, the maximum, the mean and the median of the recorded fitness values, which exclude the failures, whose fitness is a default.
4. Add the row, dimmed if there are no evaluations.
5. Return the table.
