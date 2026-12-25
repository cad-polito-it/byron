# as_lgp

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 20-Dec-2026 13:27:19 |
| **Commit** | [`9c5fa57`](https://github.com/cad-polito-it/byron/commit/9c5fa5746a78188f6ae6e326917d3ed9eee9fcaa) *feat(classes): as_lgp draws columns with colored links (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:50:14 |

## Overview

Draws an individual as a Linear Genetic Programming genome: one column of macros for each tree hung from `NODE_ZERO`, chained by dotted light-gray arrows in phenotype order, with references (`LINK` edges) as arrows in the colors of their sources. A reference to a frame points to its first macro.

If `filename` is given the figure is saved with pyplot's `savefig` and closed; otherwise it is left for pyplot to display. The function is attached to [`Individual`](../individual/Individual.md) as a method and draws the canonical representation.

Each macro is labeled with the first line of its text or, with `numbers`, with its number.

## Pseudocode

```text
if filename ≠ ∅:                                   # [1]
    fig ← draw_lgp(canonic(self), zoom, numbers)            # [1]
    fig.savefig(filename, tight, kwargs)           # [1]
    close the figure                               # [1]
else:                                              # [2]
    draw_lgp(canonic(self), zoom, numbers)                # [2]
```

## Implementation

```python
def as_lgp(self, filename: str | None = None, *, zoom: float = 1.0, numbers: bool = False, **kwargs: Any) -> None:
    if filename:
        # [step 1]
        # save to file; the border is trimmed
        fig = self.canonic_representation._draw_lgp(zoom, numbers)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        # [step 2]
        # leave the figure to pyplot's display
        self.canonic_representation._draw_lgp(zoom, numbers)
```
