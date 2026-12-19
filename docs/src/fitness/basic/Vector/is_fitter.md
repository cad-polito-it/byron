> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Vector.is_fitter

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

A vector is fitter than another if it is larger in lexicographic order, comparing the elements with their own fitness relations (so `Scalar` tolerances apply).

## Pseudocode

```text
self.check_comparable(other)       # (1)
return list(self) > list(other)    # (2)
```

## Steps

1. Run the inherited check of the class, outside an `assert`, so it runs even with `-O`.
2. Compare the lists of elements: Python finds the first pair that is not equal (with the elements' `==`) and compares it with `>`; if one list is a prefix of the other, the longer one wins.
