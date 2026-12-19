> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _check_serializable

Private function, defined in `src/byron/fitness/basic.py`.

## Overview

Checks that a fitness is exactly of a given built-in class, or of its reversed version, before saving it: a subclass would be saved, and loaded back, as its built-in parent. It raises `SerializationError` otherwise.

## Pseudocode

```text
exact ← type(fitness) is cls                                                     # (1)
reversed ← 'reverse_fitness' ∈ type(fitness).__qualname__ and MRO[1] is cls      # (2)
if not (exact or reversed): raise SerializationError                             # (3)
```

## Steps

1. Accept an object whose class is exactly `cls`.
2. Accept an object whose class was made by `reverse_fitness` (its qualified name contains `reverse_fitness`) directly from `cls`.
3. Otherwise raise `SerializationError`, suggesting to define `to_json` and to build the class in `fitness_from_json`.
