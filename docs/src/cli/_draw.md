# _draw

Function, defined in `src/byron/cli.py`.

## Overview

Draws a saved individual as a forest (`forest_figure`) or as LGP (`lgp_figure`), in an image file whose format follows its extension. The genome is rebuilt from the checkpoint alone (`_genome`), with the nodes numbered by `ids`; Matplotlib draws without a window (the `agg` backend). Used by `export` with `--format forest` or `lgp`.

## Pseudocode

```text
switch matplotlib to agg                                                # (1)
G, colors, texts ← _genome(data, individual, ids)                      # (2)
figure ← forest_figure(G, colors, zoom) or lgp_figure(G, colors, texts, zoom)  # (3)
save figure to file;  close it                                         # (4)
```

## Steps

1. Draw to files only.
2. Rebuild the genome, the colors and the texts of the macros.
3. Draw it as a forest or as LGP.
4. Save the image and free the figure.
