# _SharedValue

Class.

| | |
| --- | --- |
| Source | `framework/shared.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
| Page written | 2026-12-24 |


## Overview

The value shared by the instances of a shared parameter. It wraps an instance of the parameter, which holds the value, and remembers the `owner`, the only instance that can change it. It is slotted (`owner`, `parameter`). Created by [`make_shared_parameter`](make_shared_parameter.md), once for the unbound instances of a class and once per genome.

## `__init__`

Stores the wrapped parameter and starts with no owner.

```python
def __init__(self, parameter: ParameterABC) -> None:
    self.parameter = parameter
    self.owner = None
```
