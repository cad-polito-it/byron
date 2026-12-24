# ParameterGlobalReferenceABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Structural parameter that points to a node anywhere in the genome: a macro, or the first macro of an instance of a frame, of the class the parameter names. With a creative zeal, a new target may be created when the parameter is initialized or mutated; `None` is the sentinel for a new target in the lists of potential targets. The classes are created by [`byron.f.global_reference`](../../framework/parameter_structural_global/global_reference.md).

## `get_potential_targets`

Abstract: lists the existing legal targets, given the structure tree, plus `None` for a new target.
