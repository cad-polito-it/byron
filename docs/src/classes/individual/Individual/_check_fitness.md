> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._check_fitness

Private method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Checks that a value can be set as the fitness of the individual: it must be a `FitnessABC`, and the individual must not have a fitness yet. It is called by the fitness setter inside an `assert`, so it runs only in paranoia mode.

## Pseudocode

```text
check_valid_types(value, FitnessABC)   # (1)
assert not self.finalized             # (2)
return True                           # (3)
```

## Steps

1. Check the type of the value; `check_valid_types` logs an error and raises `ByronError` if it is not a `FitnessABC`.
2. Check that no fitness was set before; otherwise raise `AssertionError`.
3. Return `True`, so that it can be used in an `assert`.
