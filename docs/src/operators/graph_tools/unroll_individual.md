# unroll_individual

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 13-Dec-2026 10:53:16 |
| **Commit** | [`8ff5664`](https://github.com/cad-polito-it/byron/commit/8ff56644d74b2271817feda6c7d281b151ba149b) *docs: fix typos and adopt the NumPy style in docstrings* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Unrolls a frame, recursively, as a new subtree inside the genome of an individual: the root is linked to `NODE_ZERO` with a `FRAMEWORK` edge, and the parameters of the subtree get a random value. Returns the new root, or `None` if nothing was unrolled or if the individual is not valid afterwards (a node check failed). The individual must not be finalized. Counted by `monitor.failure_rate`. Used by [`random_individual`](../initializers/random_individual.md).

## Pseudocode

```text
assert individual is an Individual, top a frame or macro, not finalized   # [1]
new ← unroll_selement(top, G); if none: return ∅                          # [2]
link NODE_ZERO → new.node with a FRAMEWORK edge                           # [3]
initialize_subtree(new)                                                   # [4]
return new.node if the individual is valid, else ∅                        # [5]
```

## Implementation

```python
@monitor.failure_rate
def unroll_individual(individual: Individual, top: type[FrameABC]) -> int | None:
    # [step 1]
    assert check_valid_types(individual, Individual)
    assert check_valid_types(top, FrameABC, Macro, subclass=True)
    assert not individual.finalized, f"{PARANOIA_VALUE_ERROR}: Individual is finalized"
    G = individual.genome
    # [step 2]
    new_node_reference = unroll_selement(top, G)
    if not new_node_reference:
        return None
    # [step 3]
    G.add_edge(NODE_ZERO, new_node_reference.node, _type=FRAMEWORK)
    # [step 4]
    initialize_subtree(new_node_reference)
    # [step 5]
    if individual.valid:
        return new_node_reference.node
    else:
        return None
```
