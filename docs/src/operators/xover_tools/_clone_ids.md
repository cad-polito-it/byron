# _clone_ids

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
