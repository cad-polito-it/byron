> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__lt__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

`a < b` means that `b` is fitter than `a`.

## Pseudocode

```text
return other.is_fitter(self)  # (1)
```

## Steps

1. Return whether the other value is fitter than this one.
