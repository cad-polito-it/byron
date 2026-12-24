# _Missing

Class.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `d4a1383`, 2026-12-20, version 0.8a2.dev0 (feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids) |
| Page written | 2026-12-24 |

## Overview

A `dict` of the values of a macro that leaves the unknown placeholders as they are: a missing key `k` gives the text `{k}`, so that `str.format_map` does not fail on a placeholder that cannot be filled. Used by [`_macro_text`](_macro_text.md).

## \_\_missing\_\_

Returns the key in braces.

```python
def __missing__(self, key: str) -> str:
    return '{' + key + '}'
```
