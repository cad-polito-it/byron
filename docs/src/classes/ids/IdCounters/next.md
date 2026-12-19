> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# IdCounters.next

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Returns a new id for a key: the last one given, plus one. Each key counts on its own, so the ids of a kind are unique within the process and grow in order of creation.

## Pseudocode

```text
with the lock:                                                # (1)
    counters[key] ← counters[key] + 1                         # (1)
    return counters[key]                                      # (1)
```

## Steps

1. Under the lock, increment the counter of the key and return its new value.
