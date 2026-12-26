# counter_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Class factory: a counter, an increasing integer. With `numbered_at_dump` (the default) the number is not evolved: each [`dump`](../../classes/individual/Individual.md) numbers the counters of the individual 1, 2, 3, … in the order in which they appear in the text, so they grow from top to bottom whatever the history of the run, as line numbers must. Before the first dump a counter holds a provisional number, which node checks see. With `numbered_at_dump=False` a counter keeps its number and takes a new one, never used before, at each mutation (the only behavior until 26-dec-2026). The classes are built by [`_counter`](_counter.md), one for each value of the option. A counter wrapped by [`make_shared_parameter`](../shared/make_shared_parameter.md) is not numbered at dump.

## Pseudocode

```text
assert numbered_at_dump is a bool          # [1]
return _counter(numbered_at_dump)          # [2]
```

## Implementation

```python
def counter_parameter(numbered_at_dump: bool = True) -> type[ParameterABC]:
    # [step 1]
    assert check_valid_type(numbered_at_dump, bool)
    # [step 2]
    return _counter(numbered_at_dump)
```
