# ParameterGlobalReferenceABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `c645b63`, 2026-12-22, version 0.8a2.dev0 (refactor(operators)!: build the parameter mutations from the parameter classes) |
| Page written | 2026-12-24 |


## Overview

Structural parameter that points to a node anywhere in the genome: a macro, or the first macro of an instance of a frame, of the class the parameter names. With a creative zeal, a new target may be created when the parameter is initialized or mutated; `None` is the sentinel for a new target in the lists of potential targets. The classes are created by `byron.f.global_reference`.

## `get_potential_targets`

Abstract: lists the existing legal targets, given the structure tree, plus `None` for a new target.
