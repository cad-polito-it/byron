# EvaluatorABC._stats_table

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Builds the statistics of the evaluator as a Rich table, for `stats`, in the style of the table of the genetic operators (`src/byron/sys.py`): titled with the name of the evaluator, one row, never wrapped, with the evaluated individuals, the failures (a count and a percentage of the evaluations, red above 99% and dark yellow above 10%), the mean time, its 95% confidence interval (`_time_interval`), and the total time. A missing value is a dash; without scipy, the interval says it needs scipy. A row with no evaluations is dimmed. Added on 21-Dec-2026.

## Pseudocode

```text
n ← |times|                                                            # (1)
table ← Table(str(self), columns Evaluated, Failures,                  # (1)
              Mean time, 95% CI, Total time)                           # (1)
failures ← '<f> (<100 f / n>%)' colored, if n > 0, else '–'            # (2)
interval ← _time_interval()                                            # (3)
if interval: mean, CI ← its mean, 'low – high'                         # (3)
elif n > 0: mean ← Σ times / n;  CI ← '–', or 'needs scipy'            # (3)
else: mean, CI ← '–', '–'                                              # (3)
total ← Σ times if n > 0 else '–'                                      # (4)
table += [n, failures, mean, CI, total], dim if n = 0                  # (4)
return table                                                           # (5)
```

## Steps

1. Count the evaluations and create the table, titled in bold with the name of the evaluator (`str(self)`), so that the numbers fit on a narrow terminal, with square borders, and the columns justified to the right and never wrapped.
2. Format the failures as a count and a percentage of the evaluations, red above 99% and dark yellow above 10%.
3. Get the mean and its interval from `_time_interval`, which advances the bootstrap generator. Without an interval, one evaluation is its own mean, and the interval is a dash, or says that it needs scipy.
4. Add the row, with times in seconds to three significant digits, dimmed if there are no evaluations.
5. Return the table.
