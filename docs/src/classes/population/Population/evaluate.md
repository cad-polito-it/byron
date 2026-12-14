# Population.evaluate

Method of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

Not implemented: it raises `NotImplementedError` at once. The code after the `raise`, unreachable, shows the intended behavior: dump all the individuals, evaluate them with an evaluator stored in the population, and set their fitness. Evaluation is done by the evaluators (`EvaluatorABC.__call__`).

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`.
