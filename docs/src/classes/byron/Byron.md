# Byron

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/byron.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/byron.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A lazy, read-only view on internal information, used in the templates of the macros as `{_byron.version}`: each attribute is computed when read. The known names are `byron` and [`version`](../../cli/version.md) (the version and the codename), `nx` and `networkx` (the version of NetworkX), `python`, `system` and `os` (the system), and `machine` (the architecture and the processor, with the number of cores and the memory if `psutil` is installed). An unknown name, or an error, gives the placeholder itself, `{_byron.name}`, so that a template is never broken.

## Known bugs

- **L8** (Low): it answers every attribute lookup, so `hasattr()` is always true and `copy.deepcopy(Byron())` raises `TypeError`.

## \_\_str\_\_

Magic method: `This is Byron v<version> "<codename>"`.

## \_\_getattr\_\_

Returns the text for an attribute: the known names above; an unknown one raises a `SyntaxError` that is caught, as any other exception, and gives the placeholder.

### Pseudocode

```text
try:                                                                       # [1]
    byron, version: the version and the codename                           # [2]
    nx, networkx: the version of NetworkX                                  # [2]
    python: sys.version; system, os: platform.version()                    # [2]
    machine: architecture (processor) [+ cores and RAM, with psutil]       # [3]
    otherwise: raise SyntaxError                                           # [4]
on any Exception: return '{_byron.<item>}'                                 # [5]
```

### Implementation

{% raw %}
```python
def __getattr__(self, item: str) -> str:
    # [step 1]
    try:
        # [step 2]
        if item == 'byron' or item == 'version':
            return f'{__version__} "{__codename__}"'
        elif item == 'nx' or item == 'networkx':
            return f'{nx.__version__}'
        elif item == 'python':
            return f'{sys.version}'
        elif item == 'system' or item == 'os':
            return f'{platform.version()}'
        # [step 3]
        elif item == 'machine':
            desc = f'{platform.machine()} ({platform.processor()})'
            if psutil:
                desc += (
                    f'; {psutil.cpu_count(logical=False)} physical cores'
                    + f' ({psutil.cpu_count(logical=True)} logical)'
                    + f'; {psutil.virtual_memory().total // 2**20:,} MiB RAM'
                )
            return desc
        # [step 4]
        else:
            raise SyntaxError
    except Exception:
        # [step 5]
        # the placeholder, with its braces
        return f'{{_byron.{item}}}'
```
{% endraw %}
