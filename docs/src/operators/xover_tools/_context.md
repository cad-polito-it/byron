# _context

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the last `limit_context` classes of the TypePath of a node (the path from [`MacroZero`](../../classes/readymade_macros/MacroZero.md) to the node itself); with `limit_context` of 0 or `None` the whole TypePath is returned. The crossovers use it to tell compatible nodes.

## Implementation

```python
def _context(G, node, limit_context) -> tuple[type, ...]:
    typepath = NodeView(NodeReference(G, node)).typepath
    return typepath[-limit_context:] if limit_context else typepath
```
