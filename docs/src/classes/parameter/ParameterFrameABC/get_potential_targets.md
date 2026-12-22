# ParameterFrameABC.get_potential_targets

Abstract method of `ParameterFrameABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Lists the packed trees that a frame parameter may target, given the structure tree of the individual: the trees hung from node zero that are instances of its target frame and already the target of a frame parameter, but those that reach the node of the parameter, whose text would include the parameter itself. The classes created by `byron.f.frame_parameter` implement it (see `_frame_parameter`); `_has_legal_target` checks the current target against them. Declared on 22-Dec-2026, so that the crossovers can call it on any frame parameter.

## Pseudocode

```text
raise NotImplementedError                                        # (1)
```

## Steps

1. The base class only declares the method; see `_frame_parameter` for the implementation.
