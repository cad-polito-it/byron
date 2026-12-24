# ParameterFloatArrayABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Base class of the parameters whose value is a fixed-length array of floats. The classes are created by [`byron.f.float_array_parameter`](../../framework/parameter/float_array_parameter.md) and mutate as the float parameters, with a single standard deviation, `_sigma`, for all the elements. The value is the string of the elements joined by `SEP`; `_raw_value` keeps the list of floats. The class attributes are `RANGE`, `LENGTH`, `SEP` and `SIGMA`.

## `to_json`

Returns the value, the floats and their sigma.

```python
def to_json(self) -> dict:
    raw = list(self._raw_value) if self._raw_value is not None else None
    return {'value': self.value, 'raw': raw, 'sigma': self._sigma}
```

## `from_json`

Restores the floats, the value and the sigma (`SIGMA` if absent). A missing key or an invalid value raises [`SerializationError`](../jsonable/SerializationError.md).

```python
def from_json(self, data: dict) -> None:
    try:
        self._raw_value = None if data['raw'] is None else [float(e) for e in data['raw']]
        self.value = data['value']
        self._sigma = float(data.get('sigma', self.SIGMA))
    except (KeyError, AssertionError, TypeError, ValueError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem
```
