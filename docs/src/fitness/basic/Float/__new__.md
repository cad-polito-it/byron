> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Float.__new__

Method of `Float`, defined in `src/byron/fitness/basic.py`.

## Overview

Creates a `Float` fitness, a plain floating-point value where larger is better and equality is exact. Every creation emits a syntax hint suggesting `Scalar`, because floating-point arithmetic makes exact equality fragile.

## Pseudocode

```text
syntax_warning_hint("'Float' fitness values suffer from Floating Point … — consider using 'Scalar'")  # (1)
return float.__new__(cls, *args, **kw)                                                                # (2)
```

## Steps

1. Emit the hint, which is shown only when the log level allows it.
2. Create the value as a `float`.
