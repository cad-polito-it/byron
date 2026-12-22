# ParameterLocalReferenceABC.potential_targets

Abstract property of `ParameterLocalReferenceABC`, defined in `src/byron/classes/parameter.py`.

## Overview

The siblings of its node, in the structure tree, that a local reference may point to, in phenotype order: those before the node, the node itself and those after it, as the flags of the class allow. The classes created by `byron.f.local_reference` implement it (see `_local_reference`); `mutate` draws the new target among them, and `_has_legal_target` and `_has_broken_local_references` check the current one against them. Declared on 22-Dec-2026, with the ABC.

## Pseudocode

```text
raise NotImplementedError                                        # (1)
```

## Steps

1. The base class only declares the property; see `_local_reference` for the implementation.
