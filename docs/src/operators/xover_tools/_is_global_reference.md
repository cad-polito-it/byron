# _is_global_reference

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Tells whether a node attribute is a global reference: an instance of `ParameterGlobalReferenceABC`, the base of the classes made by `byron.f.global_reference`. Frame parameters and local references are not global references. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_copy_global_targets`.

## Pseudocode

```text
return p is a ParameterGlobalReferenceABC                                 # (1)
```

## Steps

1. Check the class of the parameter. Frame parameters, whose packed trees `_copy_subtrees` copies, and local references, which `_assemble` handles by their offsets, derive from `ParameterFrameABC` and `ParameterLocalReferenceABC`, siblings of `ParameterGlobalReferenceABC` under `ParameterStructuralABC`. Until 22-Dec-2026, a global reference was any structural parameter that was neither a frame parameter nor a local reference.
