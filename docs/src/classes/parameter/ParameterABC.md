# ParameterABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:26 |

## Overview

Base class of the parameters stored in the nodes of a macro. A parameter has a `key`, unique in the run (from the `parameter` counter of `IDS`), and a `value`, checked on assignment with `is_correct` (defined by the subclasses). It compares and hashes on class, key and value, and prints and formats as its value. Subclasses implement `mutate`; the ones created by the factories derive from one of the ABCs of `src/byron/classes/parameter.py`, and `byron.operators.mutations` makes one parameter mutation for each ABC. A class that sets `NUMBERED_AT_DUMP` (`False` here) has values that are not evolved: each dump replaces them with their position among those of this kind (26-dec-2026).

## `generate_new_key`

Static method: the next unique key of a parameter.

```python
@staticmethod
def generate_new_key() -> int:
    return IDS.next('parameter')
```

## `__init__`

Gives the parameter a new key and no value.

```python
def __init__(self) -> None:
    self._key = ParameterABC.generate_new_key()
    self._value = None
```

## `__eq__`

Magic method: equal if the classes are the same and key and value are equal.

## `__hash__`

Magic method: hash of class, key and value.

## `__str__`

Magic method.

## `__format__`

Magic method: formats the value.

## `key`

Property: the key of the parameter.

## `value`

Property: the value. The setter asserts that the new value is correct (`is_correct`) and stores it.

```python
@value.setter
def value(self, new_value: Any) -> None:
    assert self.is_correct(new_value), f"{PARANOIA_VALUE_ERROR}: Invalid value: {new_value}"
    self._value = new_value
```

## `mutate`

Abstract: mutates the value, in place.

## `reference`

Property: the structural parameter that holds a target, if there is one; `None` here. A [`ParameterStructuralABC`](ParameterStructuralABC.md) returns itself, and a [`ParameterAlternative`](ParameterAlternative.md) the reference that is its current form. The code that looks for the references of a genome reads this property, not the class of the parameter, so it also finds those inside the alternatives (25-dec-2026).

## `is_numbered_at_dump`

Property: tells whether the dump assigns the value, i.e., `NUMBERED_AT_DUMP`; a [`ParameterAlternative`](ParameterAlternative.md) answers for its current form.

## `fasten`

Binds the parameter to a node of a genome. It does nothing here: only the references, and the alternatives that may take their form, need their node.

## `unfastened_copy`

Returns a copy of the parameter bound to no node, in which a reference has no target; here, a deep copy. Used by [`_copy_subtrees`](../../operators/xover_tools/_copy_subtrees.md).

## `to_json`

Returns the value as `{'value': ...}`. Raises [`SerializationError`](../jsonable/SerializationError.md) if the value does not survive a JSON round trip ([`_is_json_value`](_is_json_value.md)); a parameter with another kind of value needs its own `to_json` and `from_json`.

### Implementation

```python
def to_json(self) -> dict:
    if not _is_json_value(self.value):
        raise SerializationError(...)
    return {'value': self.value}
```

## `from_json`

Restores the value from the data of `to_json`. A missing key or an invalid value raises [`SerializationError`](../jsonable/SerializationError.md).

```python
def from_json(self, data: dict) -> None:
    try:
        self.value = data['value']
    except (KeyError, AssertionError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem
```
