# Estimator.to_json

Method of `Estimator`, defined in `/src/byron/ea/estimator.py`.

## Overview

Returns the internal state of the estimator as JSON-able data, so that a resumed run goes on as the original one: the clock, the current probabilities, the confidence bounds, the exploitation flag, the temperature and the best fitness. The operator statistics are saved by the population.

## Pseudocode

```text
return {time, probabilities: [[name, p]], bounds: {name: [UCB, LCB]},   # (1)
        exploit, temperature, best: best.to_json() or None}             # (1)
```

## Steps

1. Return the state; `_near` is not saved, since it is recomputed from the target.
