# ParameterArrayABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 26-Dec-2026 09:56:07 |

## Overview

Base class of the parameters whose value is built from an array of symbols (`_raw_value`, a list, or `None` before the first assignment); the classes created by [`byron.g.array_parameter`](../../grammar/parameter/array_parameter.md) derive from it. The value is the text made of the symbols, so the serialization keeps both.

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

Restores the symbols first, then the value (which is checked). The symbols are converted to strings, as older checkpoints saved the integers of a range as such. A missing key or an invalid value raises [`SerializationError`](../jsonable/SerializationError.md).

```python
def from_json(self, data: dict) -> None:
    try:
        self._raw_value = None if data['raw'] is None else [str(s) for s in data['raw']]
        self.value = data['value']
    except (KeyError, AssertionError, TypeError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem
```
