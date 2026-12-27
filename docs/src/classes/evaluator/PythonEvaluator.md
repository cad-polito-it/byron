# PythonEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

An evaluator that calls a Python function, registered with `@byron.fitness_function`, on the phenotype (a string) of each individual that has no fitness. It supports three modes, chosen by `backend`: `None` for sequential evaluation, `'thread_pool'` for threads (useful when the function waits on external resources, because of the GIL), and `'joblib'` for processes (useful when it is computationally intensive, as starting processes has a considerable overhead). With `max_workers` below 2 the evaluation is sequential whatever the backend.

An exception in the function stops the run, unless `default_result` is set: then it is the fitness of that individual, converted to the type of the fitness of the others. In both cases the individual is recorded, if there is a log of the problems. It records the time and fitness of every evaluation, and the failures, so `fitness_stats` and `time_stats` work. Options `strip_phenotypes`, `max_workers` and `problems` are those of [`EvaluatorABC`](EvaluatorABC.md).

## `__init__`

Checks that the function is a fitness function and chooses the backend; without a backend, or with fewer than two workers, it falls back to sequential evaluation.

### Pseudocode

```text
super().__init__(kwargs)                                     # [1]
assert fitness_function is a @fitness_function               # [2]
if no backend or max_workers < 2: backend ← '', workers ← 1  # [3]
store function, backend, name and default result             # [4]
```

### Implementation

```python
def __init__(
    self,
    fitness_function: Callable[[str], FitnessABC],
    backend: str | None = None,
    *,
    default_result: Any = None,
    **kwargs: Any,
) -> None:
    # [step 1]
    super().__init__(**kwargs)
    # [step 2]
    assert get_byron_type(fitness_function) == FITNESS_FUNCTION, (
        f"{PARANOIA_TYPE_ERROR}: {fitness_function} is not a fitness function:"
        + " expected a function decorated with @byron.fitness_function"
    )

    # [step 3]
    if not backend or (self._max_workers is not None and self._max_workers < 2):
        backend = ''
        self._max_workers = 1

    # [step 4]
    self._fitness_function = fitness_function
    self._backend = backend
    self._fitness_function_name = fitness_function.__qualname__
    # NOTE[GX]: tolerate exceptions, on request; None, as 0 is a valid
    # result (27-dec-2026)
    self._default_result = default_result
```

## `__str__`

Gives the name of the class, with `/ThreadPool` or `/JobLib` for the parallel backends, followed by the function name in `❬❭`. Raises `NotImplementedError` for any other backend.

## `evaluate_population`

Evaluates the individuals without a fitness, with the backend selected, and records time and fitness of each. Returns at once, logging at DEBUG, if there is nothing to evaluate. The individuals that take the default result get it at the end, when the fitness of the others tells its type.

If a worker of `joblib` dies, there is no telling which individual did it: all those without a result are recorded as one `worker-crash`, and the run stops.

### Pseudocode

```text
individuals ← [(i, ind, cook(dump(i))) for i without fitness]                 # [1]
if none: log DEBUG; return                                                    # [2]
for each outcome (fitness, time, error), in order: count the call; record it  # [3]
    if no error: set the fitness; _record_success                             # [4]
    else: record the exception; _tolerate, which may raise                    # [5]
on BrokenProcessPool: record worker-crash; raise                              # [6]
give the default result to the individuals tolerated                          # [7]
```

### Implementation

```python
def evaluate_population(self, population: Population) -> None:
    # [step 1]
    individuals = [
        (i, ind, self.cook(population.dump_individual(i))) for i, ind in population.individuals_without_fitness
    ]
    # [step 2]
    if not individuals:
        byron_logging.debug("PythonEvaluator: All individuals in the population have already been evaluated")
        return

    generation, filename = population.generation, 'phenotype.txt'
    phenotypes = [P for _, _, P in individuals]
    count = 0
    tolerated = list()  # the individuals that take the default result
    # NOTE[GX]: one loop for all the backends (27-dec-2026)
    # [step 3]
    with closing(self._outcomes(phenotypes)) as outcomes:
        try:
            for (_, ind, P), (f, elapsed, error) in zip(individuals, outcomes):
                count += 1
                self._fitness_calls += 1
                self._record_evaluation(elapsed, error is not None, f)
                # [step 4]
                if error is None:
                    assert f is not None
                    ind.fitness = f
                    self._record_success((ind, P, filename), generation, seconds=elapsed)
                else:
                    # [step 5]
                    reason = f"{type(error[0]).__name__}: {error[0]}"
                    if self._problems is not None:
                        self._problems.record_time(elapsed, ind, P, filename)
                    self._record_problem(
                        'exception',
                        reason,
                        [(ind, P, filename)],
                        generation=generation,
                        seconds=elapsed,
                        traceback=error[1],
                    )
                    self._tolerate(ind, reason, error)
                    tolerated.append(ind)
        # [step 6]
        except BrokenProcessPool as problem:
            # a worker died, and there is no telling which individual did
            # it among those without a result
            self._record_problem(
                'worker-crash',
                f"{type(problem).__name__}: {problem}",
                [(ind, P, filename) for _, ind, P in individuals[count:]],
                generation=generation,
            )
            raise
    # [step 7]
    if tolerated:
        fitness = self._default_fitness(population)
        for ind in tolerated:
            ind.fitness = fitness
```

## `_default_fitness`

Converts the default result into a fitness that can be compared with that of the other individuals of the population ([`fitness_like`](../../fitness/basic/fitness_like.md)), e.g. a reversed one, or a `Scalar` even if it is an `int`. If no individual has a fitness yet, it converts it as the results of the function.

### Implementation

```python
def _default_fitness(self, population: Population) -> FitnessABC:
    if isinstance(self._default_result, FitnessABC):
        return self._default_result
    sample = next((i.fitness for _, i in population.individuals_with_fitness), None)
    if sample is None:
        return self._fitness_function.to_fitness(self._default_result)
    return fitness_like(self._default_result, sample)
```

## `_tolerate`

Raises the exception of an evaluation, unless there is a default result: then it only logs it at DEBUG. An exception that comes from another process has lost its traceback, which is added as a note.

### Implementation

```python
def _tolerate(self, individual: Individual, reason: str, error: tuple[Exception, str]) -> None:
    problem, text = error
    if self._default_result is None:
        if problem.__traceback__ is None:
            # it comes from another process
            problem.add_note(text)
        raise problem
    byron_logging.debug("%s: failed to evaluate %s (%s): using the default result", self, individual, reason)
```

## `_outcomes`

A generator of the outcomes of [`_timed_call`](_timed_call.md) on the phenotypes, in order, with the backend selected. Closing it cancels the evaluations not started yet.

### Pseudocode

```text
if sequential: _timed_call on each, when asked                  # [1]
elif thread_pool: map _timed_call over a ThreadPoolExecutor     # [2]
elif joblib: Parallel(n_jobs) over _timed_call, as a generator  # [3]
else: raise NotImplementedError                                 # [4]
```

### Implementation

```python
def _outcomes(
    self, phenotypes: list[str]
) -> Generator[tuple[FitnessABC | None, float, tuple[Exception, str] | None]]:
    # [step 1]
    if self._max_workers == 1 or not self._backend:
        # Simple, sequential, Python evaluator
        yield from (_timed_call(self._fitness_function, P) for P in phenotypes)
    # [step 2]
    elif self._backend == 'thread_pool':
        pool = ThreadPoolExecutor(max_workers=self._max_workers, thread_name_prefix=self._fitness_function_name)
        try:
            yield from pool.map(lambda P: _timed_call(self._fitness_function, P), phenotypes)
        finally:
            pool.shutdown(cancel_futures=True)
    # [step 3]
    elif self._backend == 'joblib':
        jobs = list(joblib.delayed(_timed_call)(self._fitness_function, P, True) for P in phenotypes)
        values = joblib.Parallel(n_jobs=self._max_workers if self._max_workers else -1, return_as="generator")(jobs)
        try:
            for value in values:  # not 'yield from', which would close it
                yield value
        finally:
            with warnings.catch_warnings():
                # joblib warns about the evaluations it cancels
                warnings.simplefilter('ignore')
                values.close()
    # [step 4]
    else:
        raise NotImplementedError(self._backend)
```
