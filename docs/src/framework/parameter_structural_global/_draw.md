# _draw

Function.

| | |
| --- | --- |
| Source | `framework/parameter_structural_global.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
| Page written | 2026-12-24 |


## Overview

Draws one of the options, or `None` for a new tree. As in global references, an integer zeal adds that many creation slots (`None`) to the options, and a float one is the probability of a creation; with no options the result is always `None`. Used by [`_frame_parameter.mutate`](_frame_parameter.md).

## Pseudocode

```text
if no options: return ∅                                 # [1]
if zeal is an int: choice among options + [∅] × zeal    # [2]
if random < zeal: return ∅                              # [3]
return a random option                                  # [4]
```

## Implementation

```python
def _draw(options: list, zeal: int | float) -> Any:
    # [step 1]
    if not options:
        return None
    # [step 2]
    if isinstance(zeal, int):
        return rrandom.choice(options + [None] * zeal)
    # [step 3]
    if rrandom.boolean(p_true=zeal):
        return None
    # [step 4]
    return rrandom.choice(options)
```
