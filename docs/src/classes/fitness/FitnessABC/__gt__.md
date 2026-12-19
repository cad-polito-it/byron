> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__gt__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

`a > b` means that `a` is fitter than `b`, according to `is_fitter`; for a reversed (minimization) fitness this is a smaller number.

## Pseudocode

```text
return self.is_fitter(other)  # (1)
```

## Steps

1. Return `is_fitter`.
