# _genetic_operator_mutation_proto

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The prototype of the signature of a mutation: it takes one parent and a `strength` in (0, 1], and returns a list of individuals or `None`. It only documents the signature, raises `NotImplementedError` and is called by nobody.

## Implementation

```python
def _genetic_operator_mutation_proto(parent: Individual, strength: float = 1.0) -> list[Individual] | None:
    raise NotImplementedError
```
