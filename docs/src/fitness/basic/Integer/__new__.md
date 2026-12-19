> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Integer.__new__

Method of `Integer`, defined in `src/byron/fitness/basic.py`.

## Overview

Creates an `Integer` fitness, an integer value where larger is better.

## Pseudocode

```text
return int.__new__(cls, *args, **kw)  # (1)
```

## Steps

1. Create the value as an `int`.
