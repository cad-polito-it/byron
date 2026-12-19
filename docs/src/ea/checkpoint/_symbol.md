> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _symbol

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Returns the symbol of a replacement field of a checkpoint name, as `string.Formatter.parse` gives it: the name before any attribute or index, e.g. `now` for `now.year` or `now[0]`. The format specification and the conversion are not part of the field.

## Pseudocode

```text
return field up to the first '.' or '['  # (1)
```

## Steps

1. Split the field at the first `.` or `[`, and return the first part.
