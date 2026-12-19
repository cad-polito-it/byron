> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessLog.clear

Method of `FitnessLog`, defined in `src/byron/fitness_log.py`.

## Overview

Removes all the entries from the log.

## Pseudocode

```text
self._log.clear()  # (1)
```

## Steps

1. Empty the deque; the size limit is kept.
