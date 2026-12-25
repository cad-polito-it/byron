# _sort_key

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Gives a key that orders the elements of a set the same in every run. Sets iterate in hash order and the hash of a string changes from run to run (`PYTHONHASHSEED`), which would change the random draws. Strings are ordered by their text, and classes by their ids (equal from run to run); anything else by its `repr`. Used by [`_sorted_set`](_sorted_set.md).

## Pseudocode

```text
if string: (0, text)                                    # [1]
if SElement class: (1, class id)                        # [2]
else: (2, repr)                                         # [3]
```

## Implementation

```python
def _sort_key(element: object) -> tuple:
    # [step 1]
    if isinstance(element, str):
        return 0, element
    # [step 2]
    if isinstance(element, type) and issubclass(element, SElement):
        return 1, element.BYRON_CLASS_ID
    # [step 3]
    return 2, repr(element)
```
