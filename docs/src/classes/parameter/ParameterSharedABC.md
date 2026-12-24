# ParameterSharedABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Base class of the parameters whose value is shared by all their instances in a genome. The classes are created by [`byron.f.make_shared_parameter`](../../framework/shared/make_shared_parameter.md). An instance is bound to a genome with `bind` when it enters it; until then it shares the value of all the unbound instances of its class.

## `bind`

Abstract: binds the instance to the value of its class in a genome.

## `pass_ownership`

Abstract: gives the value, if the instance owns it, to another instance of the genome. It is called when the instance leaves the genome, so that the value can still change (see [`remove_nodes`](../../tools/graph/remove_nodes.md) in `src/byron/tools/graph.py`).
