# ParameterLocalReferenceABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Structural parameter that points to a sibling of its macro: before the node of the parameter, after it, or the node itself, as the class allows. The classes are created by [`byron.f.local_reference`](../../framework/parameter_structural_local/local_reference.md).

## `potential_targets`

Abstract property: the siblings the parameter may point to, in phenotype order.
