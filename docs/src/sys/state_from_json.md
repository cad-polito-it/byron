> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# state_from_json

Function, defined in `src/byron/sys.py`.

## Overview

Restores the state of the process saved by `state_to_json`. The counters of the ids always move past the saved values and past the ids already in use, given as `nodes` and `individuals`, so new ids never collide with the loaded ones; they never move back. The random generator and the statistics of the operators are restored only if the state holds them, so `load_checkpoint(..., restore_state=False)` can pass the counters alone.

## Pseudocode

```text
IDS.from_json(state.counters or {})                                     # (1)
IDS.advance('node', max(nodes, default 0))                              # (2)
IDS.advance('individual', max(individuals, default 0))                  # (2)
if 'rrandom' ∈ state: rrandom.from_json(state.rrandom)                  # (3)
for op in get_operators(): if op.__name__ ∈ state.operators: restore op.stats  # (4)
```

## Steps

1. Move the counters past the saved values.
2. Move the node and individual counters past the ids in use, e.g. those of the loaded individuals.
3. Restore the random generator, if saved.
4. Restore the statistics of the operators that were saved and still exist.
