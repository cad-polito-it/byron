# _NotebookConsole

Class.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `da0abf7`, 2026-12-18, version 0.8a1.dev68 (fix(logging): set up only Byron's loggers, and detect notebooks through get_ipython (M18)) |
| Page written | 2026-12-24 |

## Overview

A Rich `Console` whose width is read again at every output, because a notebook has no width that the kernel can read and Rich would fall back to 80 columns. The width is [`_notebook_width()`](_notebook_width.md): `JUPYTER_COLUMNS`, or `COLUMNS`, or the default, so that changing the variable takes effect at once. The console of Byron is an instance of it in notebooks.

## size

A property with a setter. The getter returns the dimensions with the width of [`_notebook_width()`](_notebook_width.md) and the height of the console; the setter delegates to `Console.size`.

```python
@property
def size(self) -> ConsoleDimensions:
    return ConsoleDimensions(_notebook_width(), super().size.height)


@size.setter
def size(self, new_size: tuple[int, int]) -> None:
    Console.size.fset(self, new_size)
```
