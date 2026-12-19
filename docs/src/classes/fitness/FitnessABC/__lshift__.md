> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__lshift__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

`a << b` means that `b` dominates `a`.

## Pseudocode

```text
return other.is_dominant(self)  # (1)
```

## Steps

1. Return whether the other value dominates this one.
