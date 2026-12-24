# _repair_references

Function.

| | |
| --- | --- |
| Source | `operators/xover_tools.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Gives a new target to every reference without a legal one. After a splice, a reference may have lost its target (removed, or not copied), or point to a node that is no longer legal (e.g., no longer a sibling). Such references are mutated at full strength, which picks a new legal target; a global reference may create a new frame for it. Resets the cache of the node tags first, as they are stale. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if a reference has no legal target (raised by the mutation). References whose node was removed by an earlier repair (a detached component) are skipped.

## Pseudocode

```text
reset the providers of the node tags                                  # [1]
references ← [(node, param) for every structural parameter]           # [2]
for (node, param) in references:                                      # [3]
    if node is still in G and param has no legal target: param.mutate(1)   # [3]
```

## Implementation

```python
def _repair_references(G) -> None:
    # [step 1]
    G.graph[ATTRIBUTE_PROVIDERS] = set()  # the node tags are stale
    # [step 2]
    references = [(n, p) for n, p in get_node_parameters(G) if isinstance(p, ParameterStructuralABC)]
    # [step 3]
    for node, param in references:
        # a global reference may have removed a detached component
        if node in G and not _has_legal_target(param):
            param.mutate(1.0)
```
