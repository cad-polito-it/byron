# as_lgp

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/show_element.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/show_element.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Draws an individual, or a random individual made from an element of the framework (with a fixed `seed`), as an LGP genome (see [`Individual.as_lgp`](../../classes/individual/Individual.md)). In a notebook the figure is shown; otherwise it is saved in `byron_lgp.svg`.

## Known bugs

- **W3** (Weird): outside a notebook it silently writes `byron_lgp.svg` in the current directory, overwriting any previous file.

## Implementation

```python
def as_lgp(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
) -> None:
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    if notebook_mode:
        return individual.as_lgp()
    else:
        return individual.as_lgp('byron_lgp.svg')
```
