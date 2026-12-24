# _visit

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Lists the elements reachable from the top frame, depth first and in the order of [`_neighbors`](_neighbors.md); each element appears once. The position in the list is the number of the element in the signature.

## Pseudocode

```text
stack ← [top_frame]; seen ← ∅; elements ← []            # [1]
while stack: pop element; skip if seen                  # [2]
    mark seen; append to elements                       # [3]
    push its neighbors, reversed (so the first is popped first)   # [4]
return elements                                         # [5]
```

## Implementation

```python
def _visit(top_frame) -> list:
    # [step 1]
    elements, seen, stack = list(), set(), [top_frame]
    while stack:
        # [step 2]
        element = stack.pop()
        if id(element) in seen:
            continue
        # [step 3]
        seen.add(id(element))
        elements.append(element)
        # [step 4]
        stack.extend(reversed(_neighbors(element)))
    # [step 5]
    return elements
```
