# as_forest

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:50:13 |

## Overview

Draws an individual as a forest: the syntactic tree (frames and macros, with `NODE_ZERO` left out) laid out in layers with NetworkX's `multipartite_layout`, and the references drawn as arrows in the colors of their sources. If `filename` is given the figure is saved with pyplot's `savefig` (format from the extension) and closed; otherwise it is left for pyplot to display.

The function is attached to [`Individual`](../individual/Individual.md) as a method. It always draws the canonical representation of the individual, so equivalent genomes give the same figure.

Frames are labeled with their number, macros with the first line of their text; with `numbers`, all nodes are labeled with their number.

## Pseudocode

```text
if filename ≠ ∅:                                   # [1]
    fig ← draw_forest(canonic(self), zoom, numbers)         # [1]
    fig.savefig(filename, tight, kwargs)           # [1]
    close the figure                               # [1]
else:                                              # [2]
    draw_forest(canonic(self), zoom, numbers)             # [2]
```

## Implementation

```python
def as_forest(
    self, filename: str | None = None, *, zoom: float = 1.0, numbers: bool = False, **kwargs: Any
) -> None:
    if filename:
        # [step 1]
        # save to file; the border is trimmed
        fig = self.canonic_representation._draw_forest(zoom, numbers)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        # [step 2]
        # leave the figure to pyplot's display
        self.canonic_representation._draw_forest(zoom, numbers)
```
