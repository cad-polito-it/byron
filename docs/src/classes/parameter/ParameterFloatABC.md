# ParameterFloatABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Base class of the parameters whose value is a float in a half-open range `[MIN, MAX)`. The classes are created by [`byron.g.float_parameter`](../../grammar/parameter/float_parameter.md) and [`byron.g.ieee_float_parameter`](../../grammar/parameter/ieee_float_parameter.md) (whose range includes both ends) and mutate as in an evolution strategy: each instance carries its own standard deviation, `_sigma`, which adapts at every mutation; a new instance starts with `SIGMA`.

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
