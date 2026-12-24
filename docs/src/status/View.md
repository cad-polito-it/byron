# View

Class.

| | |
| --- | --- |
| Source | `status.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

A read-only, sorted view of a dictionary, used by [`Registered`](Registered.md) to show the registered operators and fitness functions. The keys are sorted, by their string if they are not comparable. `str` shows the keys, `repr` the whole content.

## \_\_init\_\_

Keeps a sorted copy of the data; keys that cannot be compared are sorted by their `str`.

```python
def __init__(self, data: dict) -> None:
    try:
        self._data = dict(sorted(data.items()))
    except TypeError:
        self._data = dict(sorted(data.items(), key=lambda k: str(k)))
```

## \_\_iter\_\_

Magic method.

## \_\_getitem\_\_

Magic method: raises `KeyError` for a missing key.

## \_\_repr\_\_

Magic method: the content, in `⟦ ⟧`.

## \_\_str\_\_

Magic method: the keys, in `⟦ ⟧`.

## items, keys, values

Return the entries, the keys and the values as tuples.
