> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_operators

Function, defined in `src/byron/sys.py`.

## Overview

Returns the genetic operators: first the built-in ones, then those registered by `@genetic_operator` elsewhere, e.g. in a user script, in the order of registration. The EAs use it when no `operators` are given, so a user operator is used as soon as it is decorated. The order matters: the EAs draw from this list, so it affects seeded runs; the built-in operators keep the order of their star import, as before 17-Dec-2026, when user operators were never found (known bug H4).

## Pseudocode

```text
B ← [o ∈ values(globals of byron.sys) | o has _byron_ and o.type = GENETIC_OPERATOR]  # (1)
return B + [o ∈ values(registry.GENETIC_OPERATORS) | o ∉ B]                          # (2)
```

## Steps

1. Collect the built-in operators: those that `byron.sys` star-imports from `byron.operators`, in insertion order, i.e. in the order of the `__all__` of each module.
2. Append the other registered operators, in the order of registration. The registry is keyed by module and qualified name, so decorating a function again (e.g., running a notebook cell twice) replaces it instead of adding a second one.
