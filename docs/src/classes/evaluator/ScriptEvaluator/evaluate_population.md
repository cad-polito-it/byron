# ScriptEvaluator.evaluate_population

Method of `ScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates all the individuals without a fitness with a single call of the script: it writes their phenotypes into files in the current directory, runs the script with all the file names, and reads one line of numbers per individual from the output, in the same order. The files are deleted afterwards, but not if the script fails, which raises and stops the run (known bug M6).

## Pseudocode

```text
todo ← population.not_finalized_individuals                                    # (1)
if todo = ∅: log debug;  return                                                # (1)
for (k, I) in todo:                                                            # (2)
    fitness_calls += 1                                                         # (2)
    files += [filename_format.format(i = I.id)]                                # (2)
    write _phenotype(population, k) to the file                                # (2)
r ← run [script, *args, *files], check = True, timeout                         # (3)
if r is None: raise RuntimeError                                               # (4)
if not r.stdout: raise RuntimeError                                            # (4)
results ← non-empty lines of r.stdout                                          # (5)
assert len(results) = len(todo)                                                # (5)
for ((k, I), line) in zip_longest(todo, results):                              # (6)
    v ← [float(t) for t in tokens of line];  if len(v) = 1: v ← v[0]           # (6)
    I.fitness ← make_fitness(v)                                                # (6)
delete the files                                                               # (7)
```

## Steps

1. Get the individuals without a fitness; if there are none, log it at DEBUG level and return.
2. For each, count a fitness call, build its file name from its id, and write its phenotype, as given by `_phenotype`, into the file, in the current directory.
3. Run the script with its arguments and all the file names, capturing the output as text; a non-zero status raises `CalledProcessError`, a timeout `TimeoutExpired`.
4. Raise `RuntimeError` if there is no output.
5. Split the output into non-empty lines; in paranoia mode, check that there is one per individual.
6. Pair the lines with the individuals in order, parse each line as floats (a single number, or a sequence), and set the fitness with `make_fitness`. With `-O`, a missing line makes `zip_longest` yield `None`, which fails with `AttributeError`.
7. Delete the phenotype files.
