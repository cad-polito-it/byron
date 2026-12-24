# _genetic_operator_initializer_proto

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | 24-Aug-2023 12:40:45 |
| **Commit** | [`efdf811`](https://github.com/cad-polito-it/byron/commit/efdf8113dd2d3297ca7a47d44fdadecabfc395b8) *Add an (almost) working xover* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The prototype of the signature of an initializer: it takes only the top frame, and returns a list of individuals or `None`. It only documents the signature, raises `NotImplementedError` and is called by nobody.

## Implementation

```python
def _genetic_operator_initializer_proto(top_frame: FrameABC) -> list[Individual] | None:
    raise NotImplementedError
```
