# EvaluatorABC.evaluate_population

Abstract method of `EvaluatorABC`, defined in `/src/byron/classes/evaluator.py`.

## Overview

Evaluates the individuals of a population that have no fitness yet, and sets their fitness. Every concrete evaluator implements it; the base implementation raises `NotImplementedError`.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`.
