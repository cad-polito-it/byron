# _visit

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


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
