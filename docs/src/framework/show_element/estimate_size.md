# estimate_size

Function.

| | |
| --- | --- |
| Source | `framework/show_element.py` |
| Code last changed | `f79aede`, 2026-12-22, version 0.8a2.dev0 (feat(sys)!: rename log_operators to operators_log and polish reports) |
| Page written | 2026-12-24 |


## Overview

Prints the approximate memory of an individual ([`Individual.size`](../../classes/individual/Individual.md)), or of a random individual made from an element of the framework (with a fixed `seed`), with a binary prefix, e.g., `≈3KiB`. The size is divided by 1,024 while it is above 1,024.

## Implementation

```python
def estimate_size(element, *, seed=42) -> None:
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    size = individual.size
    bp = ['', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi']
    i = 0
    while size > 1024:
        i += 1
        size /= 1024
    print(f"≈{size:.0f}{bp[i]}B")
```
