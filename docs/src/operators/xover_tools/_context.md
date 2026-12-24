# _context

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Gives the last `limit_context` classes of the TypePath of a node (the path from [`MacroZero`](../../classes/readymade_macros/MacroZero.md) to the node itself); with `limit_context` of 0 or `None` the whole TypePath is returned. The crossovers use it to tell compatible nodes.

## Implementation

```python
def _context(G, node, limit_context) -> tuple[type, ...]:
    typepath = NodeView(NodeReference(G, node)).typepath
    return typepath[-limit_context:] if limit_context else typepath
```
