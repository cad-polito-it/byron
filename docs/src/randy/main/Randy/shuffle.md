> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.shuffle

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Shuffles a mutable sequence in place, uniformly, and returns `None`. Unlike the draws, it does not count as a call.

## Pseudocode

```text
assert self._check_saved_state()      # (1)
self._generator.shuffle(seq)          # (2)
assert self._save_state()             # (3)
```

## Steps

1. In paranoia mode, check that nobody else used the generator.
2. Shuffle the sequence with the underlying generator.
3. In paranoia mode, record the new state.
