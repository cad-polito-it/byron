> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterSharedABC.bind

Abstract method of `ParameterSharedABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Binds an instance of a shared parameter to the value of its class in a genome, so that all the instances of the class in the genome share it, and no other genome does. The classes created by `make_shared_parameter` implement it; the code that puts a parameter in a genome calls it (`_unroll_macro`, `_copy_subtrees`, `Individual.from_json`). Added on 17-Dec-2026, with the fix of known bug H3.

## Pseudocode

```text
raise NotImplementedError                                        # (1)
```

## Steps

1. The base class only declares the method; see `make_shared_parameter` for the implementation.
