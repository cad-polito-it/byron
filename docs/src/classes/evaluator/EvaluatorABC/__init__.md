# EvaluatorABC.__init__

Method of `EvaluatorABC`, defined in `/src/byron/classes/evaluator.py`.

## Overview

Sets the two options common to all evaluators: `strip_phenotypes`, to turn each phenotype into a compact text before evaluating it, and `max_workers`, the maximum number of concurrent workers (`None` for a reasonable number chosen by the backend).

## Pseudocode

```text
if strip_phenotypes: self.cook ← EvaluatorABC.strip_phenotypes   # (1)
else: self.cook ← identity                                      # (1)
assert max_workers is None or max_workers ≥ 1                   # (2)
self._max_workers ← max_workers                                 # (2)
```

## Steps

1. Choose the function applied to every phenotype before evaluation: `strip_phenotypes` or the identity.
2. In paranoia mode, check that `max_workers` is at least 1, and store it.
