# EvaluatorABC._time_table

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Builds the table of the time statistics for `time_stats`: titled with the name of the evaluator and `Time`, never wrapped, with one row and the columns *Total*, *Mean*, *Median* (since 22-Dec-2026) and *95% CI*, the interval of the mean (`_time_interval`). Every time has two decimals, in the unit that fits it (`_format_seconds`). A missing value is a dash; without scipy, the interval says it needs scipy; a row with no evaluations is dimmed. Added on 21-Dec-2026.

## Pseudocode

```text
n ← |times|                                                           # (1)
table ← Table('<self>: Time', Total, Mean, Median, 95% CI)            # (1)
interval ← _time_interval()                                           # (2)
if interval: mean, CI ← fmt(mean), 'fmt(low) – fmt(high)'             # (2)
elif n > 0: mean ← fmt(Σ times / n);  CI ← '–', or 'needs scipy'      # (2)
else: mean, CI ← '–', '–'                                             # (2)
total ← fmt(Σ times) if n > 0 else '–'                                # (3)
median ← fmt(median(times)) if n > 0 else '–'                         # (3)
table += [total, mean, median, CI], dim if n = 0                      # (3)
return table                                                          # (4)
```

## Steps

1. Count the evaluations and create the table, with square borders and the columns justified to the right and never wrapped.
2. Get the mean and its interval from `_time_interval`, which advances the bootstrap generator, and format them with `_format_seconds` (`fmt`). Without an interval, one evaluation is its own mean, and the interval is a dash, or says that it needs scipy.
3. Add the row with the total, the mean, the median of the times and the interval, dimmed if there are no evaluations.
4. Return the table.
