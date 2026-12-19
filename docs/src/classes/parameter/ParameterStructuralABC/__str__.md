> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.__str__

Method of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

A reference prints as its target node, e.g. `n42`, or `*UNSET*` if it has none.

## Pseudocode

```text
return format(self, '')  # (1)
```

## Steps

1. Delegate to `__format__` with an empty specification.
