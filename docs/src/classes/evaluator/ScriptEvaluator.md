# ScriptEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

An evaluator that calls one external script for the whole population. The phenotypes of all individuals that need an evaluation are dumped in the current directory (named by `filename_format`, with `i` the id of the individual), then the script is called once with the options `args` followed by the file names. It must write one line of results per file, on its standard output, in the same order; each line is parsed as whitespace-separated floats.

If the script fails, times out, writes an empty output or the wrong number of lines, there is no telling which evaluation failed: `default_result`, if set, is given to every individual, otherwise `ValueError` is raised. The script needs to be executable, and may need a path (`./fitness.sh`). This evaluator does not record statistics.

## Known bugs

- **W5** (Weird): it does not record statistics, so `fitness_stats()` and `time_stats()` print empty tables.

## `__init__`

Stores the script name and the options.

### Implementation

```python
def __init__(
    self, script_name, args=None, *, filename_format='phenotype_{i:x}.txt', timeout=60, default_result='', **kwargs
):
    super().__init__(**kwargs)
    self._script_name = script_name
    self._script_options = args if args else list()
    self._file_name = filename_format
    self._timeout = timeout
    self._default_result = default_result
```

## `__str__`

Magic method.

## `evaluate_population`

Dumps the phenotypes, runs the script once on the files (always deleting them afterwards), and gives each individual the fitness read from its line of the output.

### Pseudocode

```text
individuals ← individuals without fitness                            # [1]
if none: log DEBUG; return                                         # [2]
try: count the calls; write one file per individual; run script on all files   # [3]
finally: delete the files                                          # [4]
reason ← _failure(result); results ← non-empty output lines        # [5]
if the number of lines ≠ number of individuals: reason ← ...       # [6]
if reason: every result ← _fallback(...)                           # [7]
for each (individual, line): fitness ← make_fitness(floats)        # [8]
```

### Implementation

```python
def evaluate_population(self, population):
    # [step 1]
    individuals = population.individuals_without_fitness
    # [step 2]
    if not individuals:
        byron_logging.debug("ScriptEvaluator: All individuals in the population have already been evaluated")
        return
    files = list()
    try:
        # [step 3]
        for idx, ind in individuals:
            self._fitness_calls += 1
            files.append(self._file_name.format(i=population.individuals[idx].id))
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            with open(files[-1], "w", encoding='utf-8') as dump:
                dump.write(self.cook(population.dump_individual(idx)))
        result = _run([self._script_name, *self._script_options, *files], cwd=None, timeout=self._timeout)
    finally:
        # [step 4]
        for f in files:
            if os.path.exists(f):
                os.unlink(f)

    # [step 5]
    reason = _failure(result)
    results = [s for s in result.stdout.split("\n") if s] if reason is None else []
    # [step 6]
    if reason is None and len(results) != len(individuals):
        reason = f"{len(results)} lines of results for {len(individuals)} individuals"
    # [step 7]
    # one call for all: there is no telling which evaluation failed
    if reason is not None:
        results = [self._fallback(f"{len(individuals)} individuals", reason, result)] * len(individuals)
    # [step 8]
    for ind, line in zip(individuals, results):
        value = [float(r) for r in line.split()]
        if len(value) == 1:
            value = value[0]
        ind[1].fitness = make_fitness(value)
```
