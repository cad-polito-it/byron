# _numbered

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the path of the checkpoint of a population: the template with all its symbols filled in, with `str.format_map`. Used by [`save_checkpoint`](save_checkpoint.md) and [`Checkpointer.save`](Checkpointer.md).

## Pseudocode

```text
return Path(template.format_map(_symbols(population)))      # [1]
```

## Implementation

```python
def _numbered(template: str, population: Population) -> Path:
    # [step 1]
    # NOTE[CC]: str.format with all the symbols, not only {generation}
    # (16-dec-2026)
    return Path(template.format_map(_symbols(population)))
```
