# as_forest

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/show_element.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/show_element.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:47:57 |

## Overview

Draws an individual, or a random individual made from an element of the framework (with a fixed `seed`), as a forest (see [`Individual.as_forest`](../../classes/individual/Individual.md)). `numbers` labels the macros with their number instead of their text. In a notebook the figure is shown; otherwise it is saved in `byron_forest.svg`.

## Known bugs

- **W3** (Weird): outside a notebook it silently writes `byron_forest.svg` in the current directory, overwriting any previous file.

## Implementation

```python
def as_forest(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
    numbers: bool = False,
) -> None:
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    if notebook_mode:
        return individual.as_forest(numbers=numbers)
    else:
        return individual.as_forest('byron_forest.svg', numbers=numbers)
```
