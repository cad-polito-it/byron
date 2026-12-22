# _is_local_reference

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Tells whether a node attribute is a local reference: an instance of `ParameterLocalReferenceABC`, the base of the classes made by `byron.f.local_reference`, which point to a sibling of their node. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_local_offsets` and `_root_offsets`.

## Pseudocode

```text
return p is a ParameterLocalReferenceABC                                  # (1)
```

## Steps

1. Check the class of the parameter. Until 22-Dec-2026, a local reference was told by its class defining `potential_targets`, the siblings it may point to; now the classes of the framework derive from one ABC for each kind of reference.
