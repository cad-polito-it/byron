# EvaluatorABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports (plus uncommitted changes)* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Abstract base class of the evaluators, which evaluate the individuals of a population that have no valid fitness and update them. A subclass implements `evaluate_population`; the base class makes instances callable, so `evaluator(population)` is the same call, and counts the evaluations in `fitness_calls`.

The option `strip_phenotypes` reduces each phenotype to its bare lines (no header, no empty lines, no spaces around a line) before it reaches the fitness function; `max_workers` bounds the concurrent workers of evaluators that run in parallel (`None` lets the system choose). Evaluators that record their evaluations ([`PythonEvaluator`](PythonEvaluator.md), [`ParallelScriptEvaluator`](ParallelScriptEvaluator.md)) keep the number of evaluations, failures, fitness values and times, and print them as tables with `fitness_stats` and `time_stats`; a checkpoint saves them (`stats_to_json`), so that `byron time` and `byron fitness` can show a run that is over.

## `__init__`

Chooses how phenotypes are cooked (`strip_phenotypes` or identity), checks and stores `max_workers`, and creates the empty statistics.

### Pseudocode

```text
cook ← strip_phenotypes if option else identity   # [1]
assert max_workers = ∅ or max_workers ≥ 1         # [2]
store max_workers                                 # [2]
times, failures, fitness ← ∅, 0, ∅; rng ← ∅       # [3]
```

### Implementation

```python
def __init__(self, strip_phenotypes=False, max_workers=None):
    # [step 1]
    if strip_phenotypes:
        self.cook = EvaluatorABC.strip_phenotypes
    else:
        self.cook = lambda g: g
    # [step 2]
    assert max_workers is None or check_value_range(max_workers, 1)
    self._max_workers = max_workers
    # [step 3]
    # statistics, per instance
    self._eval_times: list[float] = list()
    self._eval_failures: int = 0
    self._eval_fitness: list[float] = list()
    self._stats_rng = None
```

## `evaluate_population`

Abstract: evaluates the individuals without a fitness value and updates them.

## `fitness_calls`

Property: the number of fitness evaluations so far.

```python
@property
def fitness_calls(self) -> int:
    return self._fitness_calls
```

## `__call__`

Magic method: calls `evaluate_population`.

## `_record_evaluation`

Records one evaluation: its time, whether it failed, and, if it did not fail, the number that stands for its fitness. Called by the subclasses from the main thread only.

### Implementation

```python
def _record_evaluation(self, elapsed, failed, fitness=None):
    self._eval_times.append(elapsed)
    self._eval_failures += failed
    # a failure's fitness is a default, not a result: not recorded
    if fitness is not None and not failed:
        value = _fitness_value(fitness)
        if value is not None:
            self._eval_fitness.append(value)
```

## `stats_to_json`

Returns the statistics (name, fitness calls, times, failures, fitness values) as JSON-able data, to be saved in a checkpoint.

```python
def stats_to_json(self) -> dict:
    return {
        'name': str(self),
        # NOTE[GX]: save the fitness calls too (27-dec-2026)
        'calls': self._fitness_calls,
        'times': list(self._eval_times),
        'failures': self._eval_failures,
        'fitness': list(self._eval_fitness),
    }
```

## `stats_from_json`

Restores the statistics saved by `stats_to_json`; missing keys give empty statistics, and the fitness calls missing in an older checkpoint are the number of times.

```python
def stats_from_json(self, data: dict) -> None:
    self._eval_times = list(data.get('times', ()))
    # an older checkpoint has only the times
    self._fitness_calls = int(data.get('calls', len(self._eval_times)))
    self._eval_failures = int(data.get('failures', 0))
    self._eval_fitness = list(data.get('fitness', ()))
```

## `_time_interval`

Gives the mean evaluation time and its 95% confidence interval, or `None` with fewer than two evaluations or without scipy. The interval is bootstrapped (BCa, falling back to percentile if it is NaN) on a NumPy generator of the evaluator, seeded with `_STATS_SEED` at the first call and kept afterwards: two calls resample differently, yet the whole sequence is reproducible, and Randy is never touched.

### Pseudocode

```text
if fewer than 2 times or no scipy: return ∅        # [1]
mean ← average of times                            # [2]
if all times equal: return mean, mean, mean        # [3]
if rng = ∅: rng ← default_rng(_STATS_SEED)         # [4]
for method in (BCa, percentile):                   # [5]
    ci ← bootstrap(times, mean, 95%, method, rng)  # [5]
    if ci is not NaN: stop                         # [5]
return mean, ci.low, ci.high                       # [6]
```

### Implementation

```python
def _time_interval(self):
    # [step 1]
    if len(self._eval_times) < 2 or not scipy_available:
        return None
    # [step 2]
    mean = sum(self._eval_times) / len(self._eval_times)
    # [step 3]
    # degenerate data: scipy warns and returns NaN
    if min(self._eval_times) == max(self._eval_times):
        return mean, mean, mean
    # [step 4]
    if self._stats_rng is None:
        # NOTE[GX]: numpy.random here, not Randy: the draws only report,
        # and asking for statistics must not change the run (21-dec-2026)
        self._stats_rng = numpy.random.default_rng(_STATS_SEED)
    # [step 5]
    for method in ('BCa', 'percentile'):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            ci = scipy.stats.bootstrap(
                (self._eval_times,),
                numpy.mean,
                confidence_level=0.95,
                method=method,
                batch=1000,  # bounds the memory of the BCa jackknife
                rng=self._stats_rng,
            ).confidence_interval
        if not (numpy.isnan(ci.low) or numpy.isnan(ci.high)):
            break
    # [step 6]
    return mean, float(ci.low), float(ci.high)
```

## `_fitness_table`

Builds a one-row Rich table with the evaluations (total), the failures (red above 99% of the evaluations, dark yellow above 10%), and the minimum, maximum, mean and median of the fitness values of the evaluations that did not fail. A missing value is a dash.

### Pseudocode

```text
table ← columns Total, Failed, Min, Max, Mean, Median   # [1]
if n > 0: failed ← count, colored by failure fraction   # [2]
else: failed ← dash                                     # [2]
if fitness values: min, max, median, mean               # [3]
else: dashes                                            # [3]
add the row (dim if n = 0); return table                # [4]
```

### Implementation

```python
def _fitness_table(self) -> Table:
    n = len(self._eval_times)
    # [step 1]
    table = Table(title=f'{self}: Fitness', title_style='bold', box=box.SQUARE)
    for header in ("Total", "Failed", "Min", "Max", "Mean", "Median"):
        table.add_column(header, justify='right', no_wrap=True)
    # [step 2]
    if n:
        fraction = self._eval_failures / n
        color = 'red' if fraction > 0.99 else '#b58900' if fraction > 0.1 else ''
        text = f'{self._eval_failures:,}'
        failed = f'[{color}]{text}[/]' if color else text
    else:
        failed = '–'
    # [step 3]
    # min, max and median are values of the sample: shown as they are
    values = self._eval_fitness
    if values:
        low, high, median = (f'{f(values):g}' for f in (min, max, statistics.median))
        mean = f'{statistics.fmean(values):.2f}'
    else:
        low = high = mean = median = '–'
    # [step 4]
    table.add_row(f'{n:,}' if n else '–', failed, low, high, mean, median, style=None if n else 'dim')
    return table
```

## `_time_table`

Builds a one-row Rich table with the total time, the mean, the median and the 95% confidence interval of the mean (see `_time_interval`), each in the unit that fits it ([`_format_seconds`](_format_seconds.md)). Without scipy the interval says it needs scipy; with no evaluation everything is a dash.

### Pseudocode

```text
table ← columns Total, Mean, Median, 95% CI        # [1]
interval ← _time_interval()                        # [2]
if interval: mean and CI from it                   # [3]
elif n > 0: mean from the times; CI dash or "needs scipy"   # [4]
else: dashes                                       # [5]
total, median ← from the times (dashes if n = 0)   # [6]
add the row (dim if n = 0); return table           # [6]
```

### Implementation

```python
def _time_table(self) -> Table:
    n = len(self._eval_times)
    # [step 1]
    table = Table(title=f'{self}: Time', title_style='bold', box=box.SQUARE)
    for header in ("Total", "Mean", "Median", "95% CI"):
        table.add_column(header, justify='right', no_wrap=True)
    # [step 2]
    interval = self._time_interval()
    if interval is not None:
        # [step 3]
        mean, low, high = interval
        mean_text = _format_seconds(mean)
        ci_text = f'{_format_seconds(low)} – {_format_seconds(high)}'
    elif n:
        # [step 4]
        # one evaluation is its own mean; no interval without scipy
        mean_text = _format_seconds(sum(self._eval_times) / n)
        ci_text = '–' if scipy_available else '[dim]needs scipy[/]'
    else:
        # [step 5]
        mean_text, ci_text = '–', '–'
    # [step 6]
    total = _format_seconds(sum(self._eval_times)) if n else '–'
    median_text = _format_seconds(statistics.median(self._eval_times)) if n else '–'
    table.add_row(total, mean_text, median_text, ci_text, style=None if n else 'dim')
    return table
```

## `fitness_stats`

Prints the table of `_fitness_table` to the given Rich console (a new one on standard output by default). It returns nothing, so that a notebook does not show the table twice.

```python
def fitness_stats(self, console=None) -> None:
    (console or Console()).print(self._fitness_table())
```

## `time_stats`

Prints the table of `_time_table` to the given Rich console (a new one by default). It returns nothing, for the same reason as `fitness_stats`.

```python
def time_stats(self, console=None) -> None:
    (console or Console()).print(self._time_table())
```

## `strip_phenotypes`

Static method: reduces a dump to its bare lines: removes the [`MacroZero`](../readymade_macros/MacroZero.md) header if present, strips each line, drops empty lines. E.g., a header, `000`, an empty line, `XX      `, `111` become `000`, `XX`, `111` joined by newlines. Used as `cook` when the option `strip_phenotypes` is set.

```python
@staticmethod
def strip_phenotypes(raw_dump: str) -> str:
    # NOTE[GX]: drop the first line only if it is the header, which
    # $dump_header and $stripped may omit (16-dec-2026)
    return '\n'.join(line.strip() for line in _without_header(raw_dump).split('\n') if line.strip())
```

## `tokenize`

Static method: turns a dump into a single line of tokens separated by one space, after removing the header and splitting on white space. E.g., `(  1`, `+`, `x )` become `( 1 + x )`.

```python
@staticmethod
def tokenize(raw_dump: str) -> str:
    return ' '.join(_without_header(raw_dump).split())
```

## `_fallback`

Gives the result of a failed external evaluation: the `default_result` of the evaluator, logged at DEBUG. Without one it logs the error and raises `ValueError`, so a failure is never silently turned into a fitness.

### Pseudocode

```text
default ← self._default_result, or ''              # [1]
details ← command, cwd, reason, stderr             # [1]
if default: log at DEBUG; return default           # [2]
log the error; raise ValueError                    # [3]
```

### Implementation

```python
def _fallback(self, what, reason, result) -> str:
    # [step 1]
    default_result = getattr(self, '_default_result', '')
    details = f"command \"{result.cmdline}\" in {result.cwd}: {reason}\n---\n{result.stderr}\n---"
    # [step 2]
    if default_result:
        # NOTE[GX]: at DEBUG, not INFO: a tolerated failure is expected
        # (20-dec-2026)
        byron_logging.debug("%s: failed to evaluate %s (%s): using the default result", self, what, reason)
        byron_logging.debug("%s: %s", self, details)
        return default_result
    # [step 3]
    byron_logging.error("%s: failed to evaluate %s: %s", self, what, details)
    raise ValueError(
        f"{self} failed to evaluate {what} ({reason}): expected exit status 0 and a result"
        + " — set 'default_result' to tolerate failing evaluations"
    )
```
