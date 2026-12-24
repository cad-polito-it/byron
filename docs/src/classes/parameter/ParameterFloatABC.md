# ParameterFloatABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

Base class of the parameters whose value is a float in a half-open range `[MIN, MAX)`. The classes are created by `byron.f.float_parameter` and mutate as in an evolution strategy: each instance carries its own standard deviation, `_sigma`, which adapts at every mutation; a new instance starts with `SIGMA`.

## `to_json`

Returns the value and its standard deviation.

```python
def to_json(self) -> dict:
    return {'value': self.value, 'sigma': self._sigma}
```

## `from_json`

Restores the value and the standard deviation (`SIGMA` if absent). A missing value or an invalid one raises [`SerializationError`](../jsonable/SerializationError.md).

```python
def from_json(self, data: dict) -> None:
    try:
        self.value = data['value']
        self._sigma = float(data.get('sigma', self.SIGMA))
    except (KeyError, AssertionError, TypeError, ValueError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem
```
