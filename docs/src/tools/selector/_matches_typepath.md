# _matches_typepath

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Tells whether the ancestors of a node match a partial TypePath: the classes of the pattern must appear, consecutive and in order, among the classes of the elements of the path, the last one excluded, as it is the node itself. Since [`MacroZero`](../../classes/readymade_macros/MacroZero.md) is only at node zero, a pattern that starts with it can only match from there. The empty pattern matches every node. Used by [`select_nodes`](select_nodes.md).

## Pseudocode

```text
m ← |pattern|                                                              # [1]
classes ← the classes of the elements of the path, without the node        # [2]
return ∃ j: classes[j − m : j] = pattern                                   # [3]
```

## Implementation

```python
def _matches_typepath(path: tuple[SElement, ...], pattern: tuple[type | str, ...]) -> bool:
    # [step 1]
    m = len(pattern)
    # [step 2]
    classes = tuple(type(e) for e in path[:-1])
    # [step 3]
    # `==`, not `is`: a class equals its name (see SElementMeta)
    return any(classes[j - m : j] == pattern for j in range(m, len(classes) + 1))
```
