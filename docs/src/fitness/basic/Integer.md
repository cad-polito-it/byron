# Integer

Class

| | |
| --- | --- |
| Source | `fitness/basic.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A single integer fitness, a subclass of [`FitnessABC`](../../classes/fitness/FitnessABC.md) and of `int`; larger is better. It is the type that [`make_fitness`](make_fitness.md) gives to an integer value. It is serialized by `to_json` and rebuilt by [`fitness_from_json`](fitness_from_json.md).

## \_\_new\_\_

Builds the `int`.

```python
def __new__(cls, *args: Any, **kw: Any) -> Self:
    return int.__new__(cls, *args, **kw)
```

## \_decorate

Returns the text of the value, as shown in descriptions of individuals.

```python
def _decorate(self) -> str:
    return str(int(self))
```

## to\_json

Returns the fitness as JSON-able data, after checking that it is a built-in `Integer` (possibly reversed), see [`_check_serializable`](_check_serializable.md).

```python
def to_json(self) -> dict:
    _check_serializable(self, Integer)
    return {'type': 'Integer', 'value': int(self)}
```
