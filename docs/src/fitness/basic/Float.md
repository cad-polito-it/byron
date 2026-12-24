# Float

| 🖌️ |  |
| --- | --- |
| **Source** | [`fitness/basic.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/fitness/basic.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A single numeric fitness, a subclass of [`FitnessABC`](../../classes/fitness/FitnessABC.md) and of `float`; larger is better, and the comparison is the exact one of `float`. Creating one issues a syntax warning with a hint, because floating-point arithmetic makes equal-looking values differ (`.1+.1+.1 != .3`): [`Scalar`](Scalar.md), which compares with a tolerance, is usually better. It is serialized by `to_json` and rebuilt by [`fitness_from_json`](fitness_from_json.md).

## Known bugs

- **L29** (Low): the constructor calls [`syntax_warning_hint`](../../user_messages/messaging/syntax_warning_hint.md) outside an `assert`, so its hint also shows with `-O`.

## \_\_new\_\_

Builds the `float` after issuing the warning (through [`syntax_warning_hint`](../../user_messages/messaging/syntax_warning_hint.md), which `user_messages` routes).

```python
def __new__(cls, *args: Any, **kw: Any) -> Self:
    syntax_warning_hint(
        "'Float' fitness values suffer from Floating Point Arithmetic issues and limitations"
        + " (e.g., .1+.1+.1 != .3) — consider using 'Scalar'"
    )
    return float.__new__(cls, *args, **kw)
```

## \_decorate

Returns the text of the value, prefixed by `ℝ`, as shown in descriptions of individuals.

```python
def _decorate(self) -> str:
    return "ℝ" + str(float(self))
```

## to\_json

Returns the fitness as JSON-able data, after checking that it is a built-in `Float` (possibly reversed): a subclass would be loaded back as its parent, see [`_check_serializable`](_check_serializable.md).

```python
def to_json(self) -> dict:
    _check_serializable(self, Float)
    return {'type': 'Float', 'value': float(self)}
```
