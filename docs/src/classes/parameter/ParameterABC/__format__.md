> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.__format__

Method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Formats a parameter as its value, honoring format specifications, so that a macro text such as `{v:#x}` renders the value of `v` in hexadecimal.

## Pseudocode

```text
return format(self.value, format_spec)  # (1)
```

## Steps

1. Format the value with the given specification.
