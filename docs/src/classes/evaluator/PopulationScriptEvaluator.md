# PopulationScriptEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

An evaluator that calls one external script for the whole population. The phenotypes of all individuals that need an evaluation are dumped in the current directory (named by `filename_format`, with `i` the id of the individual), then the script is called once with the options `args` followed by the file names. It must write one line of results per file, on its standard output, in the same order; each line is parsed as whitespace-separated floats.

If the script fails, times out, writes an empty output or the wrong number of lines, there is no telling which evaluation failed: `default_result`, if set, is given to every individual, otherwise `ValueError` is raised. Such a problem is recorded once, with all the individuals of the call. If only a line is unreadable, the failure is of its individual alone. The script needs to be executable, and may need a path (`./fitness.sh`). This evaluator does not record statistics, and cannot tell the slowest individuals.

It was `ScriptEvaluator` until 27-Dec-2026.

## Known bugs

- **W5** (Weird): it does not record statistics, so `fitness_stats()` and `time_stats()` print empty tables.

## `__init__`

Stores the script name and the options. Warns if the log of the problems wants the slowest individuals, as only the time of the whole call is known.

### Implementation

```python
def __init__(
    self,
    script_name: str,
    args: Sequence[str] | None = None,
    *,
    filename_format: str = 'phenotype_{i:x}.txt',
    timeout: int | None = 60,
    default_result: str = '',
    **kwargs: Any,
) -> None:
    super().__init__(**kwargs)
    self._script_name = script_name
    self._script_options = args if args else list()
    self._file_name = filename_format
    self._timeout = timeout
    self._default_result = default_result
    if self._problems is not None and self._problems.slowest:
        user_warning(
            f"{self}: no slowest individuals: expected an evaluator that runs each individual on its own"
            + " — use 'ParallelScriptEvaluator'"
        )
```

## `__str__`

Magic method.

## `extension`

Property: the extension in `filename_format`, with the dot.

## `evaluate_population`

Dumps the phenotypes, runs the script once on the files (always deleting them afterwards), and gives each individual the fitness read from its line of the output.

### Pseudocode

```text
individuals ← individuals without fitness                                     # [1]
if none: log DEBUG; return                                                    # [2]
try: count the calls; write one file per individual; run script on all files  # [3]
finally: delete the files                                                     # [4]
problem ← _failure(result); results ← non-blank output lines                  # [5]
if the number of lines ≠ number of individuals: problem ← bad-output          # [6]
if problem: record the batch; every result ← _fallback(...)                   # [7]
elif asked, and there is output on stderr: record the batch                   # [8]
for each (individual, line): fitness ← _parse_output(line)                    # [9]
    if unreadable: record the individual; fitness ← _fallback(...)            # [10]
    set the fitness; _record_success                                          # [11]
```

### Implementation

```python
def evaluate_population(self, population: Population) -> None:
    # [step 1]
    individuals = population.individuals_without_fitness
    # [step 2]
    if not individuals:
        byron_logging.debug(
            "PopulationScriptEvaluator: All individuals in the population have already been evaluated"
        )
        return
    files = list()
    batch: list[tuple[Individual, str, str]] = list()
    # [step 3]
    try:
        for idx, ind in individuals:
            self._fitness_calls += 1
            files.append(self._file_name.format(i=population.individuals[idx].id))
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            batch.append((ind, self.cook(population.dump_individual(idx)), files[-1]))
            with open(files[-1], "w", encoding='utf-8') as dump:
                dump.write(batch[-1][1])
        result = _run([self._script_name, *self._script_options, *files], cwd=None, timeout=self._timeout)
    # [step 4]
    finally:
        for f in files:
            if os.path.exists(f):
                os.unlink(f)

    # [step 5]
    details = {'result': result, 'generation': population.generation}
    problem = _failure(result)
    results = [s for s in result.stdout.split("\n") if s.strip()] if problem is None else []
    # [step 6]
    if problem is None and len(results) != len(batch):
        problem = 'bad-output', f"{len(results)} lines of results for {len(batch)} individuals"
    # [step 7]
    if problem is not None:
        # one call for all: there is no telling which evaluation failed
        self._record_problem(*problem, batch, **details)
        results = [self._fallback(f"{len(batch)} individuals", problem[1], result)] * len(batch)
    # [step 8]
    elif self._problems is not None and self._problems.stderr and result.stderr.strip():
        self._record_problem('stderr', "output on standard error", batch, **details)
    # [step 9]
    for individual, line in zip(batch, results):
        ind = individual[0]
        try:
            fitness = _parse_output(line)
        # [step 10]
        except ValueError as error:
            if problem is not None:
                raise  # it is the default result that is wrong
            # this line is of this individual only
            reason = f"unreadable output, {error}"
            self._record_problem('bad-output', reason, [individual], **details)
            ind.fitness = _parse_output(self._fallback(ind, reason, result, error))
            continue
        # [step 11]
        ind.fitness = fitness
        if problem is None:
            self._record_success(individual, population.generation, result=result)
```
