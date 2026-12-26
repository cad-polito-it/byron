# MakefileEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

A parallel evaluator that uses `make`. For each individual it creates a temporary directory, symlinks the Makefile and the required files into it, dumps the phenotype to `filename`, runs `make` there, reads the result from the standard output, and removes the directory. Individuals are evaluated by different threads; the GIL is no problem because each thread only waits for a subprocess.

The standard output is parsed as whitespace-separated floats, so the fitness is a [`Scalar`](../../fitness/basic/Scalar.md) (one number) or a [`Lexicographic`](../../fitness/basic/Lexicographic.md) (several); a `stdout_cleaner` replaces this. A failure (non-zero exit status, timeout, empty output) gives `default_result` if set, otherwise raises `ValueError` (see [`EvaluatorABC._fallback`](EvaluatorABC.md)). This evaluator does not record statistics.

## Known bugs

- **W5** (Weird): it does not record statistics, so `fitness_stats()` and `time_stats()` print empty tables.

## `__init__`

Stores the options, remembers the current directory (the symlinks point there), and makes any required file that does not exist yet by running `make` on it (a failure raises, `check=True`).

### Implementation

```python
def __init__(
    self,
    filename,
    *,
    required_files=(),
    make_command='make',
    make_flags=('-s',),
    makefile='Makefile',
    stdout_cleaner=None,
    timeout=60,
    default_result='',
    **kwargs,
):
    super().__init__(**kwargs)
    self._filename = filename
    self._make_command = make_command
    self._make_flags = tuple(make_flags)
    self._makefile = makefile
    self._required_files = tuple(required_files)
    self._timeout = timeout
    self._byron_base_dir = os.getcwd()
    self._stdout_cleaner = stdout_cleaner
    self._default_result = default_result

    # a missing required file is a make target
    for f in self._required_files:
        if not os.path.exists(f):
            subprocess.run(
                [self._make_command, *self._make_flags, f],
                shell=False,
                check=True,
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                encoding='utf-8', errors='replace',
                timeout=self._timeout,
                capture_output=True,
            )
```

## `__str__`

Magic method.

## `_evaluate`

Evaluates one phenotype in a fresh temporary directory and returns the [`DebugInfo`](DebugInfo.md) of the `make` call. Failures are not handled here: `evaluate_population` does it.

### Pseudocode

```text
tmp ← new temporary directory                            # [1]
for f in (makefile, required files): symlink f in tmp    # [2]
write the phenotype in tmp/filename                      # [3]
return _run(make command, cwd=tmp, timeout)              # [4]
```

### Implementation

```python
def _evaluate(self, phenotype: str) -> DebugInfo:
    # [step 1]
    with tempfile.TemporaryDirectory(prefix="byron_", ignore_cleanup_errors=True) as tmp_dir:
        # [step 2]
        for f in [self._makefile, *self._required_files]:
            assert os.path.exists(f), ...
            os.symlink(os.path.join(self._byron_base_dir, f), os.path.join(tmp_dir, f))
        # [step 3]
        # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
        with open(os.path.join(tmp_dir, self._filename), "w", encoding='utf-8') as dump:
            dump.write(phenotype)
        # [step 4]
        # failures are handled by evaluate_population, see _fallback
        return _run([self._make_command, *self._make_flags], cwd=tmp_dir, timeout=self._timeout)
```

## `evaluate_population`

Dumps the phenotypes of the individuals without a fitness, runs `_evaluate` on them in a thread pool, and sets their fitness from the output (after `_fallback` if the run failed). Returns at once, logging at DEBUG, if there is nothing to do.

### Pseudocode

```text
indexes, phenotypes ← individuals without fitness, cooked dumps   # [1]
if none: log DEBUG; return                                      # [2]
for (i, result) in pool.map(_evaluate, phenotypes):             # [3]
    count the call                                              # [4]
    reason ← _failure(result)                                   # [5]
    stdout ← result.stdout, or _fallback(...) if reason         # [5]
    value ← cleaner(stdout), or floats of stdout (one: unwrapped)   # [6]
    individual i fitness ← make_fitness(value)                  # [7]
```

### Implementation

```python
def evaluate_population(self, population):
    # [step 1]
    indexes = list()
    phenotypes = list()
    for i, g in population:
        if not g.has_fitness:
            indexes.append(i)
            phenotypes.append(self.cook(population.dump_individual(i)))
    # [step 2]
    if not indexes:
        byron_logging.debug("MakefileEvaluator: All individuals in the population have already been evaluated")
        return

    # [step 3]
    with ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix="byron$") as pool:
        for i, result in zip(indexes, pool.map(self._evaluate, phenotypes)):
            # [step 4]
            self._fitness_calls += 1
            # [step 5]
            reason = _failure(result)
            stdout = result.stdout if reason is None else self._fallback(population[i], reason, result)
            # [step 6]
            if self._stdout_cleaner is None:
                value = [float(r) for r in stdout.split()]
                if len(value) == 1:
                    value = value[0]
            else:
                value = self._stdout_cleaner(stdout)
            # [step 7]
            population[i].fitness = make_fitness(value)
```
