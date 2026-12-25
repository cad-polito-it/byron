# _draw

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 24-Dec-2026 12:55:07 |
| **Commit** | [`12a1bf8`](https://github.com/cad-polito-it/byron/commit/12a1bf81ff14415007b703fa8617a1272e9fe748) *feat(cli): pick the most recent checkpoint by time, then generation (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:47:57 |

## Overview

Draws a saved individual as a forest or as LGP, in an image file. The genome is rebuilt from the checkpoint alone ([`_genome`](_genome.md)), with the nodes numbered by `ids`; Matplotlib draws without a window (the `agg` backend). The figure is made by [`forest_figure`](../classes/_individual_as/forest_figure.md) or [`lgp_figure`](../classes/_individual_as/lgp_figure.md) of `byron.classes._individual_as` (the same code as [`Individual.as_forest`](../classes/individual/Individual.md) and `as_lgp`), saved with a tight bounding box, and closed. Used by [`export`](export.md).

## Pseudocode

```text
use the file-only backend                                                          # [1]
graph, colors, texts ← _genome(data, individual, ids)                                  # [2]
figure ← forest_figure(graph, …) or lgp_figure(graph, …)                           # [3]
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
    graph, colors, texts = _genome(data, individual, ids)
    # [step 3]
    figure = forest_figure(graph, colors, zoom, texts) if kind == 'forest' else lgp_figure(graph, colors, texts, zoom)
    # [step 4]
    figure.savefig(file, bbox_inches='tight')
    plt.close(figure)
```
