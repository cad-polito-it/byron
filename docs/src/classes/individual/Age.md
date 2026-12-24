# Age

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/individual.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/individual.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The age of an individual: the generation of its birth (`None` until the EA sets it) and an *apparent age*, which [`Individual.aging`](Individual.md) increases. It is JSON-able, so it goes into checkpoints.

## `to_json`

Returns the age as JSON-able data, the two fields in a dict.

```python
def to_json(self) -> dict:
    return {'birth': self.birth, 'apparent_age': self.apparent_age}
```

## `from_json`

Restores the two fields from the data written by `to_json`.

```python
def from_json(self, data: dict) -> None:
    self.birth, self.apparent_age = data['birth'], data['apparent_age']
```

## `__iadd__`

Adds a number of generations to the apparent age, in place, so `age += n` works.

```python
def __iadd__(self, generations: int) -> Self:
    self.apparent_age += generations
    return self
```

## `__str__`

Magic method.
