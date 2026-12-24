# NodeReference

Class.

| | |
| --- | --- |
| Source | `classes/node_reference.py` |
| Code last changed | `1178780`, 2023-08-11, version 0.0a1.dev2 (Initial release) |
| Page written | 2026-12-24 |

## Overview

A named tuple that points at a node: the genome (a `MultiDiGraph`) and the id of the node. It is the argument of the tools of `byron.tools.graph`, of the parameters and of [`NodeView`](../node_view/NodeView.md). An untyped alternative (a `namedtuple` with the individual) is left in a comment of the source.
