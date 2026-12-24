# as_forest

Function.

| | |
| --- | --- |
| Source | `framework/show_element.py` |
| Code last changed | `7efc84e`, 2026-12-18, version 0.8a1.dev68 (fix(framework): annotate bnf as returning a frame class) |
| Page written | 2026-12-24 |


## Overview

Draws an individual, or a random individual made from an element of the framework (with a fixed `seed`), as a forest (see [`Individual.as_forest`](../../classes/individual/Individual.md)). In a notebook the figure is shown; otherwise it is saved in `byron_forest.svg`.

## Known bugs

- **W3** (Weird): outside a notebook it silently writes `byron_forest.svg` in the current directory, overwriting any previous file.

## Implementation

```python
def as_forest(element, *, seed=42) -> None:
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    if notebook_mode:
        return individual.as_forest()
    else:
        return individual.as_forest('byron_forest.svg')
```
