# _clone_ids

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Maps the nodes of a genome to those of its clone. [`Individual.clone`](../../classes/individual/Individual.md) gives the nodes new ids but keeps their order (see [`Node.reset_labels`](../../classes/node/Node.md)), so the nodes correspond by position. A paranoia check asserts that the two genomes have the same number of nodes and the same element class at each position.

## Implementation

```python
def _clone_ids(G, clone) -> dict[int, int]:
    assert len(G) == len(clone) and all(
        type(G.nodes[a]['_selement']) is type(clone.nodes[b]['_selement']) for a, b in zip(G.nodes, clone.nodes)
    ), f"{PARANOIA_VALUE_ERROR}: the clone does not match its genome"
    return dict(zip(G.nodes, clone.nodes))
```
