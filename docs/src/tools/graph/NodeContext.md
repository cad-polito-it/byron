# NodeContext

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 13-Dec-2026 15:00:14 |
| **Commit** | [`84735bf`](https://github.com/cad-polito-it/byron/commit/84735bfe1ab781621164b1f9a8a7a372a78fa9aa) *feat(tools): add get_context, the neighborhood of a node* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A frozen dataclass with the neighborhood of a node in the genome of an individual: `parents` (the ancestors in the structure tree, up to `NODE_ZERO`), `descendants` (all the nodes below it), `siblings` (the other children of its parent), `referenced` (the nodes that reference it, i.e., whose structural parameters have it as target) and `references` (the nodes that its structural parameters reference). The first three come from the `FRAMEWORK` edges, the last two from the `LINK` edges; a node that references itself is in both of the last two. Built by [`get_context`](get_context.md).
