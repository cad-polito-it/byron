> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.weighted_choice

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Returns an element of a sequence drawn with the given probabilities, which must sum to 1. The `Estimator` uses it to choose the operators. The cumulative sums are recomputed for each element, so it is quadratic in the length of the sequence.

## Pseudocode

```text
assert len(seq) = len(p)                                           # (1)
assert Σ p ≈ 1                                                     # (1)
r ← random_float()                                                 # (2)
return first seq[i] with p[0] + … + p[i] ≥ r                       # (3)
```

## Steps

1. Check that there is one probability per element and that they sum to 1; these are plain `assert`s.
2. Draw a uniform float in `[0, 1)`.
3. Return the first element whose cumulative probability reaches the draw. If the probabilities sum to less than the draw, as can happen without paranoia checks, `StopIteration` is raised.
