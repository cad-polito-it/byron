# ParallelScriptEvaluator.evaluate_population

Method of `ParallelScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates the individuals without a fitness in parallel threads, one script run each, and converts each output into a fitness. A failed run (non-zero exit status, timeout, empty output) takes the `default_result`, or raises `ValueError` without one (`EvaluatorABC._fallback`). Every run is recorded for `EvaluatorABC.fitness_stats` and `EvaluatorABC.time_stats`: its time, whether it failed and its fitness.

## Pseudocode

```text
for (k, I) in population with I not finalized:                                # (1)
    indexes += [k];  phenotypes += [cook(population.dump_individual(k))]      # (1)
if indexes = ∅: log debug;  return                                            # (2)
with ThreadPoolExecutor(max_workers) as pool:                                 # (3)
    for (k, r) in zip(indexes, pool.map(_evaluate, phenotypes)):              # (3)
        fitness_calls += 1                                                    # (3)
        reason ← _failure(r)                                                  # (4)
        if reason is not None:                                                # (4)
            _record_evaluation(r.elapsed, failed)                             # (4)
            r.stdout ← _fallback(population[k], reason, r)                    # (4)
        v ← [float(t) for t in tokens of r.stdout];  if len(v) = 1: v ← v[0]  # (5)
        population[k].fitness ← make_fitness(v)                               # (5)
        if reason = None: _record_evaluation(r.elapsed, ok, fitness)          # (5)
```

## Steps

1. Collect the indexes and the phenotypes of the individuals without a fitness, dumped and cooked as set by `EvaluatorABC.__init__`.
2. If there are none, log it at DEBUG level and return.
3. Run `_evaluate` on the phenotypes in a pool of threads; results come back in order. Count each call.
4. Record the run with `_record_evaluation`: its time (`DebugInfo.elapsed`, measured by `_run`) and whether it failed. A failure is recorded before `_fallback`, so a failure that raises is counted too (since 21-Dec-2026). If the run failed, use the default result as its output, or raise `ValueError` if there is none. Before 17-Dec-2026 a timeout raised `TimeoutExpired` even with a default result, and an empty output was not a failure: it gave an empty `Lexicographic`.
5. Parse every token of the output as a `float` (a single number or a sequence) and set the fitness with `make_fitness`. A run that did not fail is recorded now, with its fitness.
