> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ScriptEvaluator.evaluate_population

Method of `ScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates all the individuals without a fitness with a single call of the script: it writes their phenotypes into files in the current directory, runs the script with all the file names, and reads one line of numbers per individual from the output, in the same order. The files are always deleted. If the script fails, times out, writes nothing, or writes a different number of lines, every individual takes the `default_result`, since one call cannot tell which evaluation failed; without one, it raises `ValueError` (`EvaluatorABC._fallback`). Before 17-Dec-2026 a failure raised from `subprocess` or from an `assert` and left the files behind (known bug M6).

## Pseudocode

```text
todo ← population.not_finalized_individuals                           # (1)
if todo = ∅: log debug;  return                                       # (1)
try:                                                                  # (2)
    for (k, I) in todo:                                               # (2)
        fitness_calls += 1                                            # (2)
        files += [filename_format.format(i = I.id)]                   # (2)
        write cook(population.dump_individual(k)) to the file         # (2)
    r ← _run([script, *args, *files], cwd = None, timeout)            # (3)
finally: delete the files that exist                                  # (4)
reason ← _failure(r)                                                  # (5)
results ← non-empty lines of r.stdout if reason is None else []       # (5)
if reason is None and len(results) ≠ len(todo): reason ← 'N lines for M individuals'  # (5)
if reason is not None:                                                # (6)
    results ← [_fallback(len(todo) + ' individuals', reason, r)] × len(todo)  # (6)
for ((k, I), line) in zip(todo, results):                             # (7)
    v ← [float(t) for t in tokens of line];  if len(v) = 1: v ← v[0]  # (7)
    I.fitness ← make_fitness(v)                                       # (7)
```

## Steps

1. Get the individuals without a fitness; if there are none, log it at DEBUG level and return.
2. For each, count a fitness call, build its file name from its id, and write its phenotype, dumped and cooked as set by `EvaluatorABC.__init__`, into the file, in the current directory.
3. Run the script with its arguments and all the file names with `_run`, which reports a failure or a timeout instead of raising.
4. Delete the phenotype files in any case, even if writing them or starting the script raised.
5. Find out whether the evaluation failed: a failed run (`_failure`), or a number of non-empty lines that differs from the number of individuals.
6. If it failed, every individual takes the default result, or `ValueError` is raised without one.
7. Pair the lines with the individuals in order, parse each line as floats (a single number, or a sequence), and set the fitness with `make_fitness`.
