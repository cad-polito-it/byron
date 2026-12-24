# View

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 12:54:46 |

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
