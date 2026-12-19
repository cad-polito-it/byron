> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# EvaluatorABC.strip_phenotypes

Static method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Compacts a dump: drops the header written by `MacroZero`, if the dump starts with it (`_without_header`), strips each line, and drops the empty ones. The docstrings say that the lines are joined with spaces into a single line, but they are joined with newlines, as the tests expect (known bug L15). With the option `strip_phenotypes`, the evaluators use it as `cook` (see `__init__`). Since 16-Dec-2026 it drops the first line only if it is the header: before, it dropped it whatever it was, and the evaluators forced the header on, which a frame that declares `$stripped` would turn off.

## Pseudocode

```text
text ← _without_header(raw_dump)                                     # (1)
return '\n'.join(strip(l) for l in lines of text if strip(l))        # (2)
```

## Steps

1. Drop the first line if it is the header of `MacroZero`, recognized by the regular expression `_HEADER`; otherwise, keep it, since it is part of the program (the header is omitted with `$dump_header` false or `$stripped`).
2. Split the text on newlines, strip each line, drop the empty ones, and join them with newlines.
