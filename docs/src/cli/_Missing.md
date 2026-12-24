# _Missing

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A `dict` of the values of a macro that leaves the unknown placeholders as they are: a missing key `k` gives the text `{k}`, so that `str.format_map` does not fail on a placeholder that cannot be filled. Used by [`_macro_text`](_macro_text.md).

## \_\_missing\_\_

Returns the key in braces.

```python
def __missing__(self, key: str) -> str:
    return '{' + key + '}'
```
