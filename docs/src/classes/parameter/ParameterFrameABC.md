# ParameterFrameABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 26-Dec-2026 13:41:09 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 14:04:09 |

## Overview

Structural parameter that writes a whole frame inside its macro. The target is the root of a tree hung from `NODE_ZERO`, an instance of `TARGET_FRAME` (the class or its name). [`Individual.create_phenotype`](../individual/Individual.md) leaves such a packed tree out of the phenotype and writes its text, as a single string, where the macro has the placeholder of the parameter; outside a dump, the parameter prints the target node as any structural parameter. `CREATIVE_ZEAL` tells how eagerly it creates a new tree instead of sharing one. `STRIP` tells how the text is processed: `' '` and `''` join the texts of its macros with a space or with nothing, `'sympy'` joins them with a space and simplifies the result with SymPy, a callable is applied to the dump, `None` leaves it as it is. The classes are created by [`byron.g.frame_parameter`](../../grammar/parameter_structural_global/frame_parameter.md).

## `get_potential_targets`

Abstract: lists the packed trees the parameter may target, given the syntactic tree.
