# MakefileEvaluator.evaluate_population

Method of `MakefileEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates the individuals without a fitness in parallel threads, one `make` run each, and converts the output of each run into a fitness. A failed run (non-zero exit status, timeout, empty output) takes the `default_result`, or raises `ValueError` without one (`EvaluatorABC._fallback`). Without a `stdout_cleaner`, each whitespace-separated token becomes a `float` if it contains a dot and an `int` otherwise, so the fitness type depends on how the program prints its numbers (PROBLEMS.md M16).

## Pseudocode

```text
for (k, I) in population with I not finalized:                                 # (1)
    indexes += [k];  phenotypes += [cook(population.dump_individual(k))]       # (1)
if indexes = ∅: log debug;  return                                             # (2)
with ThreadPoolExecutor(max_workers) as pool:                                  # (3)
    for (k, r) in zip(indexes, pool.map(_evaluate, phenotypes)):               # (3)
        fitness_calls += 1                                                     # (4)
        reason ← _failure(r)                                                   # (4)
        out ← r.stdout if reason is None else _fallback(population[k], reason, r)  # (4)
        if no stdout_cleaner:                                                  # (5)
            v ← [float(t) if '.' ∈ t else int(t) for t in tokens of out]       # (5)
            if len(v) = 1: v ← v[0]                                            # (5)
        else: v ← stdout_cleaner(out)                                          # (6)
        population[k].fitness ← make_fitness(v)                                # (7)
```

## Steps

1. Collect the indexes and the phenotypes of the individuals without a fitness, dumped and cooked as set by `EvaluatorABC.__init__`.
2. If there are none, log it at DEBUG level and return.
3. Run `_evaluate` on the phenotypes in a pool of threads named `byron$…`; results come back in order.
4. Count the call. If the run failed, use the default result as its output, or raise `ValueError` if there is none; before 17-Dec-2026 any failure stopped the run (known bug M6).
5. Without a cleaner, parse every token of the output as a number; a single number is used as it is, several as a sequence.
6. With a cleaner, let it turn the output into a number or a sequence of numbers.
7. Convert the value with `make_fitness` (`Integer`, `Scalar` or `Lexicographic`) and set it.
