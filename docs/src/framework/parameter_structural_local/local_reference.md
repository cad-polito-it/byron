# local_reference

Function.

| | |
| --- | --- |
| Source | `framework/parameter_structural_local.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Class factory: returns the class of a structural parameter that references a sibling of its macro. `backward`, `loop` and `forward` tell whether it may reference a preceding sibling, its own node, or a following sibling (all true by default). The arguments are cast to booleans, so equal choices give the same class ([`_local_reference`](_local_reference.md) is cached). A `TODO` in the code asks for argument checks.

## Implementation

```python
def local_reference(backward=True, loop=True, forward=True) -> type[ParameterLocalReferenceABC]:
    # TODO: Add checks
    return _local_reference(bool(backward), bool(loop), bool(forward))
```
