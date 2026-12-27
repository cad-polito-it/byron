# _machine_signature

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 27-Dec-2026 14:08:25 |
| **Commit** | uncommitted changes |
| **Doc time** | 27-Dec-2026 14:08:25 |

## Overview

Describes the hardware of this machine, e.g. `Apple M4 Pro, 14 cores with 48 GiB RAM`: the first line of the welcome, without its label. It is computed once per process. The network name is left out, since it may change and a shared checkpoint would disclose it. Used by [`_RunTotals`](_RunTotals.md).

## Implementation

```python
@cache
def _machine_signature() -> str:
    from byron import _machine_description  # not complete when this is loaded

    return _machine_description()[0].removeprefix('Host: ')
```
