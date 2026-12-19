> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# as_lgp

Function, defined in `src/byron/framework/show_element.py`, exported as `byron.f.as_lgp`.

## Overview

Draws an element of a grammar, or an individual, as a Linear Genetic Programming genome (see `Individual.as_lgp`). For an element, a random individual is generated with a fixed seed. Outside a notebook, the drawing is silently saved as `byron_lgp.svg` in the current directory, overwriting any previous one (W3).

## Pseudocode

```text
I ← element if element is an Individual else _generate_random_individual(element, seed)  # (1)
if notebook_mode: return I.as_lgp()                                                      # (2)
return I.as_lgp('byron_lgp.svg')                                                         # (3)
```

## Steps

1. Use the individual, or generate one from the element with seed 42 by default.
2. In a notebook, draw it inline.
3. Otherwise save the figure to `byron_lgp.svg`. Both calls return `None`.
