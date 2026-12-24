# NodeContext

Class.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `84735bf`, 2026-12-13, version 0.8a1.dev67 (feat(tools): add get_context, the neighborhood of a node) |
| Page written | 2026-12-24 |

## Overview

A frozen dataclass with the neighborhood of a node in the genome of an individual: `parents` (the ancestors in the structure tree, up to `NODE_ZERO`), `descendants` (all the nodes below it), `siblings` (the other children of its parent), `referenced` (the nodes that reference it, i.e., whose structural parameters have it as target) and `references` (the nodes that its structural parameters reference). The first three come from the `FRAMEWORK` edges, the last two from the `LINK` edges; a node that references itself is in both of the last two. Built by [`get_context`](get_context.md).
