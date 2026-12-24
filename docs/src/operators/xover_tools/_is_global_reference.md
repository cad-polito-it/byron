# _is_global_reference

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Tells whether a node attribute is a global reference (a [`ParameterGlobalReferenceABC`](../../classes/parameter/ParameterGlobalReferenceABC.md)).

## Implementation

```python
def _is_global_reference(param: Any) -> bool:
    return isinstance(param, ParameterGlobalReferenceABC)
```
