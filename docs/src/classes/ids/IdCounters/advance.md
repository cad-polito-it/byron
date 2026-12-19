> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# IdCounters.advance

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Moves the counter of a key to at least a value, never back: the next id is then above it. Used after loading a checkpoint, so that new ids never collide with the loaded ones.

## Pseudocode

```text
with the lock: counters[key] ← max(counters[key], int(value))  # (1)
```

## Steps

1. Under the lock, keep the larger of the current counter and the value.
