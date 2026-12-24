# _failed_check

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/initializers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/initializers.py) |
| **Code time** | 18-Dec-2026 21:36:30 |
| **Commit** | [`94158eb`](https://github.com/cad-polito-it/byron/commit/94158ebba884031e02a6d0858ce4cb66f57bb170) *fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Describes the first node check that an invalid individual fails, as the reason of an abort of [`random_individual`](random_individual.md); if every check passes it says that the individual was not valid.

## Implementation

```python
def _failed_check(individual: Individual) -> str:
    G = individual.genome
    for node, selement in G.nodes(data='_selement'):
        for check in type(selement).NODE_CHECKS:
            if not check(NodeView(NodeReference(G, node))):
                return f"the check {_describe_check(check)} of {type(selement)!r} failed"
    return "the individual was not valid"
```
