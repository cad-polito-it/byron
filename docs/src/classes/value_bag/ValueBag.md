# ValueBag

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/value_bag.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/value_bag.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A wrapper around a dictionary for reading parameters and options. A *safe key* can be used as a Python identifier; a *reserved key* starts with `$` and then follows the same rules. A `ValueBag` can be used almost as a standard `dict` with string keys, but: it is read-only (the setters raise `NotImplementedError`) and hashable; all the keys are available with `_keys()`, `_values()` and `_items()`, while only the safe keys are shown by `keys()`, `values()`, `items()`, by iteration, and by parameter expansion (`**bag`); the safe keys can be read as attributes (`bag.foo`); the default value of a missing key is `None`, or `False` for a flag (`$name`). The templates of the macros are filled with a `ValueBag`; `|` and `|=` merge two of them (`|=` updates in place, through the parent `update`).

## \_\_init\_\_

Builds the bag from a mapping, an iterable of pairs, another bag (copying all its items, including reserved ones) and keyword items.

## \_\_str\_\_

Magic method: the sorted items, as in a dict, in doubled braces.

{% raw %}
```python
def __str__(self) -> str:
    return "{{" + ", ".join(f"{k!r}: {self[k]!r}" for k in sorted(super().keys())) + "}}"
```
{% endraw %}

## \_\_repr\_\_

Magic method: the class and the address.

## \_\_setitem\_\_, \_\_delitem\_\_, \_\_setattr\_\_, \_\_delattr\_\_

Magic methods that make the bag read-only: they raise `NotImplementedError`.

## \_\_missing\_\_

Gives the value of a missing key: `False` for a flag key (`$name`), `None` otherwise.

## \_\_getattr\_\_

Reads a safe key as an attribute (in paranoia mode, checking that the key is a string and a safe key).

## \_\_iter\_\_

Magic method: the iterator of the parent (all the keys, in spite of the note above).

## \_\_or\_\_, \_\_ior\_\_

Merge another mapping: `|` returns a new bag with all the items of both, `|=` updates the bag in place with those of the other.

```python
def __or__(self, other: Mapping[Any, Any]) -> ValueBag:
    new = ValueBag(self._items())
    if isinstance(other, ValueBag):
        new.update(other._items())
    else:
        new.update(other.items())
    return new
```

## keys, values, items

Like the methods of `dict`, but for the safe keys only, and they return lists, not views, by design.

```python
def keys(self) -> list[Any]:
    return [k for k in super().keys() if ValueBag.SAFE_KEY.fullmatch(k)]
```

## \_keys, \_values, \_items

Like the methods of `dict`, for all the keys.

## \_\_hash\_\_

Magic method: the hash of the sorted tuple of the safe items; a `todo` in the source.

### Known bugs

- **L36** (Low): unfinished (`# todo`): it raises `TypeError` for unhashable values or keys with incomparable values.

