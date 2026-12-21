# _is_local_reference

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Tells whether a node attribute is a local reference: a structural parameter whose class has `potential_targets`, the siblings it may point to, as the classes made by `byron.f.local_reference` do. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_local_offsets`, `_root_offsets` and `_is_global_reference`.

## Pseudocode

```text
return p is a ParameterStructuralABC and type(p) has potential_targets    # (1)
```

## Steps

1. Check the class of the parameter.
