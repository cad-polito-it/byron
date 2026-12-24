# remove_nodes

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 18-Dec-2026 19:31:01 |
| **Commit** | [`a2e29f8`](https://github.com/cad-polito-it/byron/commit/a2e29f80e5bd8fdd24dc6badaad6fa0f2ff55ea3) *fix: harden SymPy strip, shared values, Randy, references and names* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Removes nodes from a genome, and passes on the shared values they own. A removed node may hold the owner of a shared value, the only instance that can change it; after the removal, the owner gives the value to another instance left in the genome (`pass_ownership`). The check is done only for the owners among the removed nodes; nodes not in the genome are ignored.

## Pseudocode

```text
nodes ← those of `nodes` that are in G                                             # [1]
owners ← the shared parameters that own their value, among those of the nodes       # [2]
remove the nodes from G                                                            # [3]
for owner ∈ owners: owner.pass_ownership(G)                                        # [4]
```

## Implementation

```python
def remove_nodes(G: nx.MultiDiGraph, nodes: Iterable[int]) -> None:
    # [step 1]
    nodes = [n for n in nodes if n in G]
    # [step 2]
    # collected before the removal, which would lose the parameters
    owners = [p for n in nodes for p in G.nodes[n].values() if isinstance(p, ParameterSharedABC) and p.is_owner]
    # [step 3]
    G.remove_nodes_from(nodes)
    # [step 4]
    for owner in owners:
        owner.pass_ownership(G)
```
