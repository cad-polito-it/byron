# _without_header

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns a dump without its first line if that line is the header written by [`MacroZero`](../readymade_macros/MacroZero.md); otherwise returns the dump unchanged. Used by [`EvaluatorABC.strip_phenotypes`](EvaluatorABC.md) and `EvaluatorABC.tokenize`.

## Pseudocode

```text
first, rest ← split raw_dump at the first newline   # [1]
return rest if first matches the header else raw_dump   # [2]
```

## Implementation

```python
def _without_header(raw_dump: str) -> str:
    # [step 1]
    first, _, rest = raw_dump.partition('\n')
    # [step 2]
    # the header may be omitted ($dump_header), so test it
    return rest if _HEADER.fullmatch(first) else raw_dump
```
