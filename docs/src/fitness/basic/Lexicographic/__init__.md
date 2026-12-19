> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Lexicographic.__init__

Method of `Lexicographic`, defined in `src/byron/fitness/basic.py`.

## Overview

Creates a vector fitness from plain values, converting each with `type_` (`Scalar` by default). This is what `make_fitness` returns for a sequence. The class docstring shows an API that does not exist (L29).

## Pseudocode

```text
assert values is a non-empty Sequence           # (1)
Vector.__init__(self, [type_(v) for v in values])  # (2)
```

## Steps

1. In paranoia mode, check that `values` is a sequence and not empty.
2. Convert each value to `type_` and initialize the vector with them.
