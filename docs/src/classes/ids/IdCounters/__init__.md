> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# IdCounters.__init__

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Creates a set of id counters, one per key, all starting at 0. The process-wide instance is `IDS`, the only source of ids in Byron: nodes (`'node'`), parameter keys (`'parameter'`), individuals (`'individual'`), classes (`'selement'`) and the numbers of the automatic class names (`'name:<base name>'`). Added on 17-Dec-2026: before, the ids came from three private class attributes and from `uuid1()`.

## Pseudocode

```text
self._counters ← defaultdict(int)                             # (1)
self._lock ← threading.Lock()                                 # (2)
```

## Steps

1. Start every counter at 0, so that the first id of each key is 1; a key exists as soon as it is used.
2. Create the lock that makes `next` and `advance` safe across threads: evaluators run threads, and a `+=` on a dictionary entry is not atomic.
