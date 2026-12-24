# as_forest

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Draws an individual as a forest: the structure tree (frames and macros, with `NODE_ZERO` left out) laid out in layers with NetworkX's `multipartite_layout`, and the references drawn as colored arrows. If `filename` is given the figure is saved with pyplot's `savefig` (format from the extension) and closed; otherwise it is left for pyplot to display.

The function is attached to [`Individual`](../individual/Individual.md) as a method. It always draws the canonical representation of the individual, so equivalent genomes give the same figure.

## Pseudocode

```text
if filename ≠ ∅:                                   # [1]
    fig ← draw_forest(canonic(self), zoom)         # [1]
    fig.savefig(filename, tight, kwargs)           # [1]
    close the figure                               # [1]
else:                                              # [2]
    draw_forest(canonic(self), zoom)               # [2]
```

## Implementation

```python
def as_forest(self, filename: str | None = None, *, zoom: float = 1.0, **kwargs: Any) -> None:
    if filename:
        # [step 1]
        # save to file; the border is trimmed
        fig = self.canonic_representation._draw_forest(zoom)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        # [step 2]
        # leave the figure to pyplot's display
        self.canonic_representation._draw_forest(zoom)
```
