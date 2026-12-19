> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# local_reference

Factory function, defined in `src/byron/framework/parameter_structural_local.py`.

## Overview

Returns the class of a local reference, a parameter that points to a sibling of its node (e.g., a jump within a bunch of instructions). `backward`, `loop` and `forward` allow targets before the node, the node itself, and after it; all are allowed by default. The arguments are not checked (a `TODO` says so).

## Pseudocode

```text
return _local_reference(bool(backward), bool(loop), bool(forward))  # (1)
```

## Steps

1. Convert the three flags to booleans, so that equivalent arguments share the cached class, and return it.
