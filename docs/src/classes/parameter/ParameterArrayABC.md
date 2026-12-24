# ParameterArrayABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

Base class of the parameters whose value is built from an array of symbols (`_raw_value`, a list, or `None` before the first assignment); the framework classes created by `byron.f.array_parameter` derive from it. The value is the text made of the symbols, so the serialization keeps both.

## `to_json`

Returns the value and the list of symbols (`None` if there is none).

```python
def to_json(self) -> dict:
    return {
        'value': self.value,
        'raw': list(self._raw_value) if self._raw_value is not None else None,
    }
```

## `from_json`

Restores the symbols first, then the value (which is checked). A missing key or an invalid value raises [`SerializationError`](../jsonable/SerializationError.md).

```python
def from_json(self, data: dict) -> None:
    try:
        self._raw_value = None if data['raw'] is None else list(data['raw'])
        self.value = data['value']
    except (KeyError, AssertionError, TypeError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem
```
