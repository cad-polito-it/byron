# _genetic_operator_xover_proto

Function.

| | |
| --- | --- |
| Source | `registry.py` |
| Code last changed | `efdf811`, 2023-08-24, version 0.8a1.dev13 (Add an (almost) working xover) |
| Page written | 2026-12-24 |

## Overview

The prototype of the signature of a crossover with two parents: it returns a list of individuals or `None`. It only documents the signature, raises `NotImplementedError` and is called by nobody.

## Implementation

```python
def _genetic_operator_xover_proto(p1: Individual, p2: Individual) -> list[Individual] | None:
    raise NotImplementedError
```
