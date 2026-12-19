> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# exception

Function, exported as `byron.logging.exception`, defined in `src/byron/logging.py`.

## Overview

Logs `message % args` at level ERROR, with the traceback of the exception being handled on the logger `'byron'`, as the function `exception` of the standard `logging`. The formatting is deferred: pass the values as arguments, not in an f-string.

## Pseudocode

```text
kwargs.stacklevel ← kwargs.stacklevel or 2   # (1)
logger.exception(message, *args, **kwargs)  # (2)
```

## Steps

1. Unless the caller sets it, set `stacklevel` to 2, so that the record names the caller and not this function.
2. Pass the message to the logger; while a progress bar is shown, Rich prints it above the bars.
