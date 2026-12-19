> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessLog.__init__

Method of `FitnessLog`, defined in `src/byron/fitness_log.py`.

## Overview

Creates the log of the values returned by a fitness function, with timestamps. Only the `list` backend exists, a deque that keeps the last `max_size` entries (10,000 by default; `None` for no limit).

## Pseudocode

```text
if backend = 'list':                                                  # (1)
    self._log ← deque(maxlen = max_size) if max_size is not None else deque()  # (1)
    self._max_size ← max_size                                         # (1)
else: raise NotImplementedError                                       # (2)
```

## Steps

1. For the `list` backend, create a bounded or unbounded deque and remember the limit.
2. Raise `NotImplementedError` for any other backend.
