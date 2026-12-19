> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy._strength_to_scale

Private static method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Converts a strength in `[0, 1]` into the standard deviation, relative to the size of the range, of the Gaussian perturbation used by the draws: `sqrt(1 / (1 − s) − 1)`, which is 0 for strength 0, 1 for strength 0.5, and grows without bound toward 1; above 0.999 it is capped at 50. A `None` strength raises `TypeError`.

## Pseudocode

```text
if strength > 0.999: return 50                  # (1)
return sqrt(1 / (1 − strength) − 1)             # (2)
```

## Steps

1. For strengths close to 1, return 50, i.e., a perturbation much wider than the range, which is practically uniform.
2. Otherwise return `sqrt(s / (1 − s))`.
