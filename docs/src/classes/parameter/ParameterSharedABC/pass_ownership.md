> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterSharedABC.pass_ownership

Abstract method of `ParameterSharedABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Gives the value of a shared parameter, if the instance owns it, to another instance of its class in a genome. It is called when the instance leaves the genome, by `remove_nodes`, so that the value can still change. The classes created by `make_shared_parameter` implement it. Added on 18-Dec-2026, with the fix of M21.

## Pseudocode

```text
raise NotImplementedError                                        # (1)
```

## Steps

1. The base class only declares the method; see `make_shared_parameter` for the implementation.
