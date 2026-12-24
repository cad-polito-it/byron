# ParameterLocalReferenceABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Structural parameter that points to a sibling of its macro: before the node of the parameter, after it, or the node itself, as the class allows. The classes are created by `byron.f.local_reference`.

## `potential_targets`

Abstract property: the siblings the parameter may point to, in phenotype order.
