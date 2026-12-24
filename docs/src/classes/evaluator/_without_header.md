# _without_header

Function.

| | |
| --- | --- |
| Source | `classes/evaluator.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |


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
