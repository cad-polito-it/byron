> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__ge__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

`a >= b` means that `b` is not fitter than `a`.

## Pseudocode

```text
return not self.__lt__(other)  # (1)
```

## Steps

1. Return the negation of `<`.
