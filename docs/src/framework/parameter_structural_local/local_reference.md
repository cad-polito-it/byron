# local_reference

Function.

| | |
| --- | --- |
| Source | `framework/parameter_structural_local.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

Class factory: returns the class of a structural parameter that references a sibling of its macro. `backward`, `loop` and `forward` tell whether it may reference a preceding sibling, its own node, or a following sibling (all true by default). The arguments are cast to booleans, so equal choices give the same class ([`_local_reference`](_local_reference.md) is cached). A `TODO` in the code asks for argument checks.

## Implementation

```python
def local_reference(backward: bool = True, loop: bool = True, forward: bool = True) -> type[ParameterLocalReferenceABC]:
    # TODO: Add checks
    return _local_reference(bool(backward), bool(loop), bool(forward))
```
