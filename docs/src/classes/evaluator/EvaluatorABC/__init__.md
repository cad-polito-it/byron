# EvaluatorABC.__init__

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Sets the two options common to all evaluators: `strip_phenotypes`, to turn each phenotype into a compact text before evaluating it (see `_phenotype`), and `max_workers`, the maximum number of concurrent workers (`None` for a reasonable number chosen by the backend).

## Pseudocode

```text
self._strip_phenotypes ← strip_phenotypes       # (1)
assert max_workers is None or max_workers ≥ 1   # (2)
self._max_workers ← max_workers                 # (2)
```

## Steps

1. Store the `strip_phenotypes` flag, which `_phenotype` reads.
2. In paranoia mode, check that `max_workers` is at least 1, and store it.
