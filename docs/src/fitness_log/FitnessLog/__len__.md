> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessLog.__len__

Method of `FitnessLog`, defined in `src/byron/fitness_log.py`.

## Overview

The number of entries currently in the log, at most `max_size`.

## Pseudocode

```text
return len(self._log)  # (1)
```

## Steps

1. Return the length of the deque.
