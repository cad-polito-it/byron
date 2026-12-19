> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# reset

Function, exported as `byron.logging.reset`, defined in `src/byron/logging.py`.

## Overview

Removes all the progress bars, shown or hidden, and stops their display, leaving it on the screen as it is. Use it after a run interrupted before stopping its bars, e.g., by an exception or by the user in a notebook.

## Pseudocode

```text
clear the stack of bars                   # (1)
if display: stop it and drop it           # (2)
```

## Steps

1. Forget all the bars.
2. Stop the Rich display, if any, so the next bar shown starts a new one.
