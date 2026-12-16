# ParallelScriptEvaluator.evaluate_population

Method of `ParallelScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates the individuals without a fitness in parallel threads, one script run each, and converts each output into a fitness. When a run fails and `default_result` is set, that text is used as its output; when it is not set, the failure is logged and raises `ValueError`.

## Pseudocode

```text
for (k, I) in population with I not finalized:                                # (1)
    indexes += [k];  phenotypes += [cook(population.dump_individual(k))]      # (1)
if indexes = ∅: log debug;  return                                            # (2)
with ThreadPoolExecutor(max_workers) as pool:                                 # (3)
    for (k, r) in zip(indexes, pool.map(_evaluate, phenotypes)):              # (3)
        fitness_calls += 1                                                    # (3)
        if r.returncode ≠ 0 and default_result:                               # (4)
            log info and debug;  r.stdout ← default_result + '\n'             # (4)
        else if r.returncode ≠ 0:                                             # (5)
            log errors;  raise ValueError                                     # (5)
        v ← [float(t) for t in tokens of r.stdout];  if len(v) = 1: v ← v[0]  # (6)
        population[k].fitness ← make_fitness(v)                               # (6)
```

## Steps

1. Collect the indexes and the phenotypes of the individuals without a fitness, dumped and cooked as set by `EvaluatorABC.__init__`.
2. If there are none, log it at DEBUG level and return.
3. Run `_evaluate` on the phenotypes in a pool of threads; results come back in order. Count each call.
4. If the script failed and a default result is set, log the failure (at INFO level, with the command and its standard error at DEBUG level) and use the default as output.
5. If it failed and there is no default, log the failure and the standard error at ERROR level and raise `ValueError`, suggesting to set `default_result`.
6. Parse every token of the output as a `float` (a single number or a sequence) and set the fitness with `make_fitness`. An empty output gives an empty list, i.e., an empty `Lexicographic`, which fails in paranoia mode.
