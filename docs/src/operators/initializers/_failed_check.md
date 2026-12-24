# _failed_check

Function.

| | |
| --- | --- |
| Source | `operators/initializers.py` |
| Code last changed | `94158eb`, 2026-12-18, version 0.8a1.dev68 (fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34) |
| Page written | 2026-12-24 |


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
