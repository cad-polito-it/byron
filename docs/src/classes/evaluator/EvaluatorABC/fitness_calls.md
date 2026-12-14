# EvaluatorABC.fitness_calls

Property of `EvaluatorABC`, defined in `/src/byron/classes/evaluator.py`.

## Overview

The number of fitness evaluations done so far by this evaluator. The EAs use it for the budget `max_fitness`.

## Pseudocode

```text
return self._fitness_calls  # (1)
```

## Steps

1. Return the counter; it starts at 0 as a class attribute and becomes an instance attribute at the first increment.
