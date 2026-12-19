> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# fitness_from_json

Function, defined in `src/byron/fitness/basic.py`.

## Overview

Builds a fitness from the data saved by its `to_json`. Fitness values are immutable, so they are built anew rather than deserialized into an existing object. The supported types are the built-in ones, possibly reversed; `None` gives `None`.

## Pseudocode

```text
if data is None: return None                                                  # (1)
if data.type ∉ {Float, Integer, Scalar, Vector, Lexicographic}: raise SerializationError  # (2)
C ← reverse_fitness(type) if data.reversed else type                          # (3)
if data has values:                                                           # (4)
    f ← C.__new__(C);  Vector.__init__(f, [fitness_from_json(v) for v in data.values])  # (4)
    return f                                                                  # (4)
if data has rel_tol: return C(data.value, rel_tol, abs_tol)                   # (5)
return C(data.value)                                                          # (6)
```

## Steps

1. A missing fitness stays missing.
2. Look up the class by name; an unknown name raises `SerializationError`.
3. If the data is marked as reversed, use the reversed class, which `reverse_fitness` caches, so the same class object is returned each time.
4. For vectors, create the object without calling its initializer and fill it directly with the deserialized elements, so that `Lexicographic` does not convert them again.
5. For `Scalar`, pass the saved tolerances.
6. For the other scalar types, pass the value. Creating a `Float` emits its hint about floating-point issues.
