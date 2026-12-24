# _numbered

Function.

| | |
| --- | --- |
| Source | `ea/checkpoint.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
| Page written | 2026-12-24 |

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
