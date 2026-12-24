# local_reference

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_local.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_local.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Class factory: returns the class of a structural parameter that references a sibling of its macro. `backward`, `loop` and `forward` tell whether it may reference a preceding sibling, its own node, or a following sibling (all true by default). The arguments are cast to booleans, so equal choices give the same class ([`_local_reference`](_local_reference.md) is cached). A `TODO` in the code asks for argument checks.

## Implementation

```python
def local_reference(backward: bool = True, loop: bool = True, forward: bool = True) -> type[ParameterLocalReferenceABC]:
    # TODO: Add checks
    return _local_reference(bool(backward), bool(loop), bool(forward))
```
