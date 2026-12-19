> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _NotebookConsole.size

Property with a setter, of the class `_NotebookConsole` (a subclass of `rich.console.Console`), defined in `src/byron/logging.py`.

## Overview

The size of the console that Byron uses in a notebook. Rich reads the size of a console at every output; in a notebook it cannot read it from a terminal and would fall back to 80 columns, so the width comes from `_notebook_width` at every output, and setting `JUPYTER_COLUMNS` or `COLUMNS` takes effect at once, without restarting the kernel. In a terminal Byron uses a plain `Console`, which already follows the terminal and its resizing. Added on 18-Dec-2026, for `M18`; before, the width was read once, when Byron was imported.

## Pseudocode

```text
get: return ConsoleDimensions(_notebook_width(), height of Console.size)  # (1)
set: Console.size ← new_size                                              # (2)
```

## Steps

1. Take the width from the environment and the height from Rich.
2. Keep Rich's setter, which fixes the width and height Rich would compute; the getter still takes the width from the environment.
