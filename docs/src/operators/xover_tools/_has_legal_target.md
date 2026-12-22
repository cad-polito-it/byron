# _has_legal_target

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Tells whether a structural parameter points to one of its legal targets. The parameter check only requires a target to exist; after a splice, a reference may also point to a node that is no longer legal, e.g. a local reference to a node that is no longer a sibling, or on the wrong side. Local references (`ParameterLocalReferenceABC`) list their targets in `potential_targets`, global references and frame parameters (`ParameterGlobalReferenceABC`, `ParameterFrameABC`) through `get_potential_targets`.

Used by the crossovers between macro bunches of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and by the crossovers of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_repair_references`.

## Pseudocode

```text
t ← param.value                                                            # (1)
if t is None or t is not in the graph: return false                        # (1)
if param is a ParameterLocalReferenceABC:                                  # (2)
    return t in potential_targets                                          # (2)
if param is a ParameterGlobalReferenceABC or a ParameterFrameABC:          # (3)
    return t in get_potential_targets(get_structure(G))                    # (3)
return true                                                                # (4)
```

## Steps

1. A reference without a target, or with a missing one, is not legal.
2. A local reference must point to one of its potential targets.
3. So must a global reference or a frame parameter, whose potential targets depend on the structure tree. Until 22-Dec-2026 the kinds were told by the methods of their classes, `potential_targets` and `get_potential_targets`, rather than by their ABCs.
4. Any other structural parameter only needs an existing target.
