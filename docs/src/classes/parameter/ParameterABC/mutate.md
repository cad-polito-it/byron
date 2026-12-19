> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.mutate

Abstract method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Changes the value of the parameter at random; each concrete parameter class implements it. `strength` goes from 0 (smallest possible change, or no change) to 1 (a completely new random value); `mutate(1)` is used to initialize new parameters.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`; the classes built by the parameter factories override it.
