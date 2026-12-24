# check_no_duplicates

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/checks.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/checks.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

A paranoia check, meant for `assert`s: tells whether a collection has no duplicated element, and raises [`ByronError`](../exception/ByronError.md) (`PARANOIA_VALUE_ERROR`) after logging the duplicates if it has. It is quadratic (`list.index`) and works on unhashable elements; the duplicates are sorted in the log, so they must be comparable.

## Pseudocode

```text
seq ← list(obj)                                                    # [1]
if some element is not at its first index: dups ← those elements   # [2]
    log them, sorted; fail                                         # [3]
return True                                                        # [4]
```

## Known bugs

- **L40** (Low): the duplicates are collected in a `set` and sorted for the log, so duplicated elements that are unhashable, or that cannot be compared, raise `TypeError` instead of [`ByronError`](../exception/ByronError.md).

## Implementation

```python
def check_no_duplicates(obj: Collection) -> bool:
    # [step 1]
    seq = list(obj)
    # [step 2]
    if any(i != seq.index(x) for i, x in enumerate(seq)):
        dups = set(x for i, x in enumerate(seq) if i != seq.index(x))
        # [step 3]
        byron_logging.error("ValueError: duplicated elements: %s", ", ".join(repr(_) for _ in sorted(dups)))
        raise ByronError(PARANOIA_VALUE_ERROR)
    # [step 4]
    return True
```
