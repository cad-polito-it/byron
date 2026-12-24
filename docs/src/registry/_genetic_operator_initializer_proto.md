# _genetic_operator_initializer_proto

Function.

| | |
| --- | --- |
| Source | `registry.py` |
| Code last changed | `efdf811`, 2023-08-24, version 0.8a1.dev13 (Add an (almost) working xover) |
| Page written | 2026-12-24 |

## Overview

The prototype of the signature of an initializer: it takes only the top frame, and returns a list of individuals or `None`. It only documents the signature, raises `NotImplementedError` and is called by nobody.

## Implementation

```python
def _genetic_operator_initializer_proto(top_frame: FrameABC) -> list[Individual] | None:
    raise NotImplementedError
```
