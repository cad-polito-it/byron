# _has_legal_target

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Tells whether a structural parameter points to a legal target: false if it has none or the target is not in the graph; a local reference must point to one of its `potential_targets`; a global reference or a frame parameter to one of its `get_potential_targets`; any other structural parameter is always legal. It branches on the ABCs (22-dec-2026). Used by [`_repair_references`](_repair_references.md).

## Pseudocode

```text
target ← param.value; if none or not in the graph: return ⊥    # [1]
if local reference: return target ∈ potential_targets          # [2]
if global reference or frame parameter: return target ∈ get_potential_targets   # [3]
return ⊤                                                       # [4]
```

## Implementation

```python
def _has_legal_target(param: ParameterStructuralABC) -> bool:
    # [step 1]
    target = param.value
    if target is None or target not in param.graph:
        return False
    # NOTE[CC]: branch on the ABCs, not on the attributes (22-dec-2026)
    # [step 2]
    if isinstance(param, ParameterLocalReferenceABC):
        return target in param.potential_targets
    # [step 3]
    if isinstance(param, (ParameterGlobalReferenceABC, ParameterFrameABC)):
        return target in param.get_potential_targets(get_structure(param.graph))
    # [step 4]
    return True
```
