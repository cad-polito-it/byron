# _genetic_operator_mutation_proto

Function.

| | |
| --- | --- |
| Source | `registry.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

The prototype of the signature of a mutation: it takes one parent and a `strength` in (0, 1], and returns a list of individuals or `None`. It only documents the signature, raises `NotImplementedError` and is called by nobody.

## Implementation

```python
def _genetic_operator_mutation_proto(parent: Individual, strength: float = 1.0) -> list[Individual] | None:
    raise NotImplementedError
```
