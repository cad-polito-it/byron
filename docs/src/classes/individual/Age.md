# Age

Class.

| | |
| --- | --- |
| Source | `classes/individual.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |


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
