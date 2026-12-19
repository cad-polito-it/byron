> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# check_valid_types

Function, defined in `src/byron/user_messages/checks.py`.

## Overview

Like `check_valid_type`, but accepts several types: the check passes if the object matches any of them. It returns `True` or logs an error and raises `ByronError`; it gives no hint.

## Pseudocode

```text
for valid in valid_types:                                                               # (1)
    if (not subclass and obj is a valid) or (subclass and obj is a class derived from valid):  # (1)
        return True                                                                     # (1)
log error 'TypeError: invalid type … expected A or B …'                                 # (2)
raise ByronError(PARANOIA_TYPE_ERROR)                                                   # (2)
```

## Steps

1. Try each type in order and return `True` at the first match.
2. If none matches, log the type and the `repr` of the object and the expected types joined by "or", and raise `ByronError`.
