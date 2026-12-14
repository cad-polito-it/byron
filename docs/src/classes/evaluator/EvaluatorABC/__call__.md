# EvaluatorABC.__call__

Method of `EvaluatorABC`, defined in `/src/byron/classes/evaluator.py`.

## Overview

Makes an evaluator callable: `evaluator(population)` evaluates the individuals of the population that have no fitness.

## Pseudocode

```text
self.evaluate_population(population)  # (1)
```

## Steps

1. Call `evaluate_population`; nothing is returned.
