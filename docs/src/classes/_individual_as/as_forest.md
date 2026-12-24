# as_forest

Function.

| | |
| --- | --- |
| Source | `classes/_individual_as.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |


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
def as_forest(self, filename: str | None = None, *, zoom: float = 1.0, **kwargs) -> None:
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
