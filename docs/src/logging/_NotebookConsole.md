# _NotebookConsole

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 18-Dec-2026 20:44:17 |
| **Commit** | [`da0abf7`](https://github.com/cad-polito-it/byron/commit/da0abf7e7140f396d762135005d2e250103bfc3a) *fix(logging): set up only Byron's loggers, and detect notebooks through get_ipython (M18)* |
| **Doc time** | 24-Dec-2026 13:20:07 |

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
