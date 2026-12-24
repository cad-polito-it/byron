# ParameterFrameABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Structural parameter that writes a whole frame inside its macro. The target is the root of a tree hung from `NODE_ZERO`, an instance of `TARGET_FRAME` (the class or its name). [`Individual.dump`](../individual/Individual.md) leaves such a packed tree out of the phenotype and writes its text, as a single string, where the macro has the placeholder of the parameter; outside a dump, the parameter prints the target node as any structural parameter. `CREATIVE_ZEAL` tells how eagerly it creates a new tree instead of sharing one. `STRIP` tells how the text is processed: `'strip'` dumps it with the option `$stripped`, `'sympy'` also simplifies it with SymPy, a callable is applied to the dump, `None` leaves it as it is. The classes are created by `byron.f.frame_parameter`.

## `get_potential_targets`

Abstract: lists the packed trees the parameter may target, given the structure tree.
