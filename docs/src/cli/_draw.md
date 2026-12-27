# _draw

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Draws a saved individual as a forest or as LGP, in an image file, whose extension sets the format (PNG without one). The genome is rebuilt from the file alone ([`_genome`](_genome.md)), with the nodes numbered by `ids`; Matplotlib draws without a window (the `agg` backend). The figure is made by [`forest_figure`](../classes/_individual_as/forest_figure.md) or [`lgp_figure`](../classes/_individual_as/lgp_figure.md) of `byron.classes._individual_as` (the same code as [`Individual.as_forest`](../classes/individual/Individual.md) and `as_lgp`), saved with a tight bounding box, and closed. Used by [`export_image`](export_image.md).

## Implementation

```python
def _draw(kind: str, data: dict, individual: dict, ids: dict[int, int], file: Path) -> None:
    import matplotlib.pyplot as plt

    from byron.classes._individual_as import forest_figure, lgp_figure

    plt.switch_backend('agg')  # files only, no window
    graph, colors, texts = _genome(data, individual, ids)
    figure = forest_figure(graph, colors, 1.0, texts) if kind == 'forest' else lgp_figure(graph, colors, texts, 1.0)
    format_ = file.suffix.removeprefix('.').lower() or 'png'
    if format_ not in figure.canvas.get_supported_filetypes():
        _fail(f"Unknown format of image '{format_}': expected an extension such as '.png', '.svg' or '.pdf'")
    file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(file, format=format_, bbox_inches='tight')
    plt.close(figure)
```
