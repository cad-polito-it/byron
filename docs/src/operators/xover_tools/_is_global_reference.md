# _is_global_reference

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Tells whether a node attribute is a global reference: a structural parameter that is neither a frame parameter nor a local reference. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_copy_global_targets` and `_describe`.

## Pseudocode

```text
return p is a ParameterStructuralABC                                      # (1)
       and p is not a ParameterFrameABC and not _is_local_reference(p)    # (1)
```

## Steps

1. Exclude frame parameters, whose packed trees `_copy_subtrees` copies, and local references, which `_assemble` handles by their offsets.
