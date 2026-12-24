# IdentifiableABC

Class.

| | |
| --- | --- |
| Source | `classes/identifiable.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

The abstract base class of the objects that have an identity: two instances of the same class are equal, and have the same hash, if their `_identity` is equal. A subclass defines the property `_identity`, which must be hashable. Instances of different classes are never equal (the check is `isinstance(other, self.__class__)`, so a subclass may equal its parent, but not the other way round).

## \_identity

An abstract property, to be defined by the subclasses: the hashable identity of the object.

## \_\_hash\_\_

Magic method: the hash of the identity.

## \_\_eq\_\_

Tells whether the other object is an instance of the class of this one, with the same identity.

```python
def __eq__(self, other: object) -> bool:
    if other is None or not isinstance(other, self.__class__):
        return False
    else:
        return self._identity == other._identity
```
