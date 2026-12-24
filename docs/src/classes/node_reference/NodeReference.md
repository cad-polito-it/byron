# NodeReference

Class.

| | |
| --- | --- |
| Source | `classes/node_reference.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

A named tuple that points at a node: the genome (a `MultiDiGraph`) and the id of the node. It is the argument of the tools of `byron.tools.graph`, of the parameters and of [`NodeView`](../node_view/NodeView.md). An untyped alternative (a `namedtuple` with the individual) is left in a comment of the source.
