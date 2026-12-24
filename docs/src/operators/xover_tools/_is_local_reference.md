# _is_local_reference

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Tells whether a node attribute is a local reference (a [`ParameterLocalReferenceABC`](../../classes/parameter/ParameterLocalReferenceABC.md)). The kinds of references are told by their ABCs, no longer by their attributes (22-dec-2026).

## Implementation

```python
def _is_local_reference(param: Any) -> bool:
    return isinstance(param, ParameterLocalReferenceABC)
```
