# _SharedValue

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/shared.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/shared.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The value shared by the instances of a shared parameter. It wraps an instance of the parameter, which holds the value, and remembers the `owner`, the only instance that can change it. It is slotted (`owner`, `parameter`). Created by [`make_shared_parameter`](make_shared_parameter.md), once for the unbound instances of a class and once per genome.

## `__init__`

Stores the wrapped parameter and starts with no owner.

```python
def __init__(self, parameter: ParameterABC) -> None:
    self.parameter = parameter
    self.owner = None
```
