> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _copy_value

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Copies the value of a parameter into another one through its setter, which checks it in paranoia mode, and reports whether the value changed. An array parameter also takes the list of symbols of the donor (`_raw_value`), so that its next partial mutation starts from the new value.

Used by the genetic operator `parameter_uniform_crossover`, directly or through other helpers.

## Pseudocode

```text
if param.value = donor.value: return false                                 # (1)
if param is an array: param._raw_value ← deepcopy(donor._raw_value)        # (2)
param.value ← deepcopy(donor.value)                                        # (3)
return true                                                                # (4)
```

## Steps

1. An equal value is not a change.
2. Copy the symbols of an array parameter.
3. Copy the value through the setter.
4. Report the change.
