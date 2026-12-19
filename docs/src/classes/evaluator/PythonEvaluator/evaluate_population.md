> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# PythonEvaluator.evaluate_population

Method of `PythonEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates the individuals without a fitness by calling the fitness function on their phenotypes, sequentially, in a thread pool, or in `joblib` processes. The fitness function, being decorated, already returns fitness objects. Any exception raised by the function stops the evaluation and reaches the EA.

## Pseudocode

```text
todo ← [(k, I, cook(population.dump_individual(k))) for (k, I) in population.not_finalized_individuals]  # (1)
if todo = ∅: log debug;  return                                                                          # (2)
if max_workers = 1 or no backend:                                                                        # (3)
    for (_, I, P) in todo: fitness_calls += 1;  I.fitness ← f(P)                                         # (3)
else if backend = 'thread_pool':                                                                         # (4)
    for (I, v) in zip(individuals, ThreadPoolExecutor(max_workers).map(f, phenotypes)):                  # (4)
        fitness_calls += 1;  I.fitness ← v                                                               # (4)
else if backend = 'joblib':                                                                              # (5)
    values ← joblib.Parallel(n_jobs = max_workers or −1, as generator)(f(P) for each P)                  # (5)
    for (I, v) in zip(individuals, values): fitness_calls += 1;  I.fitness ← v                           # (5)
else: raise NotImplementedError                                                                          # (6)
```

## Steps

1. Get the phenotype of every individual without a fitness as `cook(population.dump_individual(k))`: the dump of its canonic representation, compacted by `strip_phenotypes` if the evaluator was created with that option (see `EvaluatorABC.__init__`).
2. If there is nothing to evaluate, log it at DEBUG level and return.
3. Sequentially, call the function on each phenotype and set the fitness, counting each call.
4. With threads, map the function over the phenotypes in a pool of `max_workers` threads (a default number if `None`), named after the function, and set the results in order.
5. With `joblib`, run the calls in parallel processes (all cores if `max_workers` is `None`) and set the results in order as they arrive. The fitness function and the phenotypes must be picklable.
6. Raise `NotImplementedError` for an unknown backend. Setting the fitness also updates the statistics of the operators (see `Individual.fitness`).
