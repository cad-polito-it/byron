# NodeReference

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/node_reference.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/node_reference.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A named tuple that points at a node: the genome (a `MultiDiGraph`) and the id of the node. It is the argument of the tools of `byron.tools.graph`, of the parameters and of [`NodeView`](../node_view/NodeView.md). An untyped alternative (a `namedtuple` with the individual) is left in a comment of the source.
