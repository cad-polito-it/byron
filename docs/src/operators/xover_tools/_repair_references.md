# _repair_references

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/xover_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/xover_tools.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:29 |

## Overview

Gives a new target to every reference without a legal one. After a splice, a reference may have lost its target (removed, or not copied), or point to a node that is no longer legal (e.g., no longer a sibling). Such references are mutated at full strength, which picks a new legal target; a global reference may create a new frame for it. Resets the cache of the node tags first, as they are stale. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if a reference has no legal target (raised by the mutation). References whose node was removed by an earlier repair (a detached component) are skipped. A reference that is the form of an alternative of parameters is mutated alone, so the form stays.

## Pseudocode

```text
reset the providers of the node tags                                  # [1]
references ← [(node, param) for every reference, also in alternatives]   # [2]
for (node, param) in references:                                      # [3]
    if node is still in G and param has no legal target: param.mutate(1)   # [3]
```

## Implementation

```python
def _repair_references(G) -> None:
    # [step 1]
    G.graph[ATTRIBUTE_PROVIDERS] = set()  # the node tags are stale
    # [step 2]
    references = [(n, p.reference) for n, p in get_node_parameters(G) if p.reference is not None]
    # [step 3]
    for node, param in references:
        # a global reference may have removed a detached component
        if node in G and not _has_legal_target(param):
            param.mutate(1.0)
```
