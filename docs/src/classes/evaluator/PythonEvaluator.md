# PythonEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 26-Dec-2026 12:23:50 |
| **Commit** | [`9cb168e`](https://github.com/cad-polito-it/byron/commit/9cb168ea1c7a260c4056acc5e5a5473ba89432d7) *feat(evaluator): add evaluation statistics with a fitness and a time table* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 12:23:50 |

## Overview

An evaluator that calls a Python function, registered with `@byron.fitness_function`, on the phenotype (a string) of each individual that has no fitness. It supports three modes, chosen by `backend`: `None` for sequential evaluation, `'thread_pool'` for threads (useful when the function waits on external resources, because of the GIL), and `'joblib'` for processes (useful when it is computationally intensive, as starting processes has a considerable overhead). With `max_workers` below 2 the evaluation is sequential whatever the backend.

It records the time and fitness of every evaluation (never a failure: an exception in the function propagates), so `fitness_stats` and `time_stats` work. Options `strip_phenotypes` and `max_workers` are those of [`EvaluatorABC`](EvaluatorABC.md).

## `__init__`

Checks that the function is a fitness function and chooses the backend; without a backend, or with fewer than two workers, it falls back to sequential evaluation.

### Pseudocode

```text
super().__init__(kwargs)                                   # [1]
assert fitness_function is a @fitness_function             # [2]
if no backend or max_workers < 2: backend ← '', workers ← 1   # [3]
store function, backend, name                              # [4]
```

### Implementation

```python
def __init__(self, fitness_function, backend=None, **kwargs):
    # [step 1]
    super().__init__(**kwargs)
    # [step 2]
    assert get_byron_type(fitness_function) == FITNESS_FUNCTION, ...
    # [step 3]
    if not backend or (self._max_workers is not None and self._max_workers < 2):
        backend = ''
        self._max_workers = 1
    # [step 4]
    self._fitness_function = fitness_function
    self._backend = backend
    self._fitness_function_name = fitness_function.__qualname__
```

## `__str__`

Gives the name of the class, with `/ThreadPool` or `/JobLib` for the parallel backends, followed by the function name in `❬❭`. Raises `NotImplementedError` for any other backend.

## `evaluate_population`

Evaluates the individuals without a fitness, with the backend selected, and records time and fitness of each. Returns at once, logging at DEBUG, if there is nothing to evaluate.

### Pseudocode

```text
individuals ← [(i, ind, cook(dump(i))) for i without fitness]   # [1]
if none: log DEBUG; return                                     # [2]
if sequential: for each: fitness_calls += 1; fitness, time ← timed_call; record    # [3]
elif thread_pool: map timed_call over a ThreadPoolExecutor     # [4]
    for each result: fitness_calls += 1; set the fitness; record   # [4]
elif joblib: Parallel(n_jobs) over timed_call, as a generator  # [5]
    for each result: fitness_calls += 1; set the fitness; record   # [5]
else: raise NotImplementedError                                # [6]
```

### Implementation

```python
def evaluate_population(self, population):
    # [step 1]
    individuals = [
        (i, ind, self.cook(population.dump_individual(i))) for i, ind in population.individuals_without_fitness
    ]
    # [step 2]
    if not individuals:
        byron_logging.debug("PythonEvaluator: All individuals in the population have already been evaluated")
        return

    if self._max_workers == 1 or not self._backend:
        # [step 3]
        # simple, sequential evaluator
        for _, ind, P in individuals:
            self._fitness_calls += 1
            ind.fitness, elapsed = _timed_call(self._fitness_function, P)
            self._record_evaluation(elapsed, False, ind.fitness)
    elif self._backend == 'thread_pool':
        # [step 4]
        # the results come back in the order of the individuals
        with ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix=self._fitness_function_name) as pool:
            for ind, (f, elapsed) in zip(
                (ind for _, ind, _ in individuals),
                pool.map(lambda P: _timed_call(self._fitness_function, P), (P for _, _, P in individuals)),
            ):
                self._fitness_calls += 1
                ind.fitness = f
                self._record_evaluation(elapsed, False, f)
    elif self._backend == 'joblib':
        # [step 5]
        # n_jobs=-1: all the cores
        jobs = list(joblib.delayed(_timed_call)(self._fitness_function, P) for _, _, P in individuals)
        values = joblib.Parallel(n_jobs=self._max_workers if self._max_workers else -1, return_as="generator")(jobs)
        for ind, (f, elapsed) in zip((ind for _, ind, _ in individuals), values):
            self._fitness_calls += 1
            ind.fitness = f
            self._record_evaluation(elapsed, False, f)
    else:
        # [step 6]
        raise NotImplementedError(self._backend)
```
