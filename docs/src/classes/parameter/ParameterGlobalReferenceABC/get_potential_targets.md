# ParameterGlobalReferenceABC.get_potential_targets

Abstract method of `ParameterGlobalReferenceABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Lists the existing nodes that a global reference may point to, given the structure tree of the individual: the macros of the target class, or the first macro of each instance of the target frame, within the scope of the reference. The list may hold `None`, the sentinel for a new target. The classes created by `byron.f.global_reference` implement it (see `_global_reference`), and ignore the tree; `mutate` draws the new target among them, and `_has_legal_target` checks the current one against them. Declared on 22-Dec-2026, with the ABC.

## Pseudocode

```text
raise NotImplementedError                                        # (1)
```

## Steps

1. The base class only declares the method; see `_global_reference` for the implementation.
