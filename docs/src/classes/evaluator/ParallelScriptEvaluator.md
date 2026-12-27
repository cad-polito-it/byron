# ParallelScriptEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

A parallel evaluator that runs an external script on each individual. For each one it creates a temporary directory, symlinks the other required files into it, dumps the phenotype to `filename`, runs the script there with `flags`, the file name and the other required files as arguments, reads the result from the standard output, and removes the directory. Individuals are evaluated by different threads.

The output is parsed as whitespace-separated floats, as in [`MakefileEvaluator`](MakefileEvaluator.md). A failure (non-zero exit status, timeout, empty or unreadable output) gives `default_result` if set, otherwise raises `ValueError`. It records time, failures and fitness of every evaluation, so `fitness_stats` and `time_stats` work.

## `__init__`

Stores the options and the current directory (the symlinks point there).

### Implementation

```python
def __init__(
    self, script, filename, *, other_required_files=(), flags=tuple(), timeout=60, default_result='', **kwargs
):
    super().__init__(**kwargs)
    self._script = script
    self._filename = filename
    self._flags = tuple(flags)
    self._other_required_files = tuple(other_required_files)
    self._timeout = timeout
    self._default_result = default_result
    self._byron_base_dir = os.getcwd()
```

## `__str__`

Magic method.

## `_evaluate`

Evaluates one phenotype in a fresh temporary directory and returns the [`DebugInfo`](DebugInfo.md) of the script call. Failures, timeouts included, are handled by `evaluate_population`.

### Pseudocode

```text
tmp ← new temporary directory                         # [1]
symlink each other required file in tmp               # [2]
write the phenotype in tmp/filename                   # [3]
return _run([script, flags, filename, files], tmp)    # [4]
```

### Implementation

```python
def _evaluate(self, phenotype: str) -> DebugInfo:
    # [step 1]
    with tempfile.TemporaryDirectory(prefix="byron_", ignore_cleanup_errors=True) as tmp_dir:
        # [step 2]
        for f in [*self._other_required_files]:
            assert os.path.exists(f), ...
            os.symlink(os.path.join(self._byron_base_dir, f), os.path.join(tmp_dir, f))
        # [step 3]
        # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
        with open(os.path.join(tmp_dir, self._filename), "w", encoding='utf-8') as dump:
            dump.write(phenotype)
        # [step 4]
        # a timeout is a failure too, see _fallback
        return _run(
            [self._script, *self._flags, self._filename, *self._other_required_files],
            cwd=tmp_dir,
            timeout=self._timeout,
        )
```

## `evaluate_population`

Dumps the phenotypes of the individuals without a fitness, runs `_evaluate` on them in a thread pool, and sets their fitness from the outcomes with [`_evaluate_result`](EvaluatorABC.md), which handles the failures and the problems. Returns at once, logging at DEBUG, if there is nothing to do.

### Pseudocode

```text
indexes, phenotypes ← individuals without fitness, cooked dumps  # [1]
if none: log DEBUG; return                                       # [2]
for each result of _evaluate, in a thread pool, in order:        # [3]
    count the call; _evaluate_result                             # [4]
```

### Implementation

```python
def evaluate_population(self, population: Population) -> None:
    # [step 1]
    indexes = list()
    phenotypes = list()
    for i, g in population:
        if not g.has_fitness:
            indexes.append(i)
            phenotypes.append(self.cook(population.dump_individual(i)))
    # [step 2]
    if not indexes:
        byron_logging.debug(
            "ParallelScriptEvaluator: All individuals in the population have already been evaluated"
        )
        return

    # [step 3]
    with ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix="byron$") as pool:
        for i, phenotype, result in zip(indexes, phenotypes, pool.map(self._evaluate, phenotypes)):
            # [step 4]
            self._fitness_calls += 1
            self._evaluate_result((population[i], phenotype, self._filename), result, population.generation)
```
