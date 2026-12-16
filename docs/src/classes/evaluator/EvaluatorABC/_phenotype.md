# EvaluatorABC._phenotype

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Returns the phenotype of an individual of a population, given by its index, as the evaluators pass it to the fitness function, the script or the makefile. With the option `strip_phenotypes`, the individual is dumped without the header and its lines are stripped; otherwise, the dump is returned as the population renders it, with its extra parameters.

## Pseudocode

```text
if self._strip_phenotypes:                                                         # (1)
    return _strip_lines(population.dump_individual(index, {$dump_header: False}))  # (1)
return population.dump_individual(index)                                           # (2)
```

## Steps

1. With `strip_phenotypes`, dump the individual with the population's extra parameters and the option `$dump_header` turned off, then strip its lines with `_strip_lines`. Turning off the header, instead of dropping the first line as `strip_phenotypes` does, keeps the first line of the program when the population already dumps without a header.
2. Otherwise, return the dump of the population, header included unless its extra parameters turn it off.
