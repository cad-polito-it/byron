# _draw

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `d4a1383`, 2026-12-20, version 0.8a2.dev0 (feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids) |
| Page written | 2026-12-24 |

## Overview

Draws a saved individual as a forest or as LGP, in an image file. The genome is rebuilt from the checkpoint alone ([`_genome`](_genome.md)), with the nodes numbered by `ids`; Matplotlib draws without a window (the `agg` backend). The figure is made by [`forest_figure`](../classes/_individual_as/forest_figure.md) or [`lgp_figure`](../classes/_individual_as/lgp_figure.md) of `byron.classes._individual_as` (the same code as [`Individual.as_forest`](../classes/individual/Individual.md) and `as_lgp`), saved with a tight bounding box, and closed. Used by [`export`](export.md).

## Pseudocode

```text
use the file-only backend                                                          # [1]
G, colors, texts ← _genome(data, individual, ids)                                  # [2]
figure ← forest_figure(G, colors, zoom) or lgp_figure(G, colors, texts, zoom)      # [3]
save and close                                                                     # [4]
```

## Implementation

```python
def _draw(kind: str, data: dict, individual: dict, ids: dict[int, int], file: Path, zoom: float) -> None:
    import matplotlib.pyplot as plt

    from byron.classes._individual_as import forest_figure, lgp_figure

    # [step 1]
    # files only, no window
    plt.switch_backend('agg')
    # [step 2]
    G, colors, texts = _genome(data, individual, ids)
    # [step 3]
    figure = forest_figure(G, colors, zoom) if kind == 'forest' else lgp_figure(G, colors, texts, zoom)
    # [step 4]
    figure.savefig(file, bbox_inches='tight')
    plt.close(figure)
```
