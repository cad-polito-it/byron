# ParameterSharedABC

Class.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `a2e29f8`, 2026-12-18, version 0.8a1.dev68 (fix: harden SymPy strip, shared values, Randy, references and names) |
| Page written | 2026-12-24 |


## Overview

Base class of the parameters whose value is shared by all their instances in a genome. The classes are created by `byron.f.make_shared_parameter`. An instance is bound to a genome with `bind` when it enters it; until then it shares the value of all the unbound instances of its class.

## `bind`

Abstract: binds the instance to the value of its class in a genome.

## `pass_ownership`

Abstract: gives the value, if the instance owns it, to another instance of the genome. It is called when the instance leaves the genome, so that the value can still change (see [`remove_nodes`](../../tools/graph/remove_nodes.md) in `src/byron/tools/graph.py`).
