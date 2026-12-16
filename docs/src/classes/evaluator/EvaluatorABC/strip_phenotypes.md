# EvaluatorABC.strip_phenotypes

Static method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Compacts a dump that starts with the header: drops its first line (the header written by `MacroZero`), strips each line, and drops the empty ones. The docstrings say that the lines are joined with spaces into a single line, but they are joined with newlines, as the tests expect (known bug L15). The evaluators do not call it: with the option `strip_phenotypes`, `_phenotype` dumps the individual without the header and calls `_strip_lines`, so that the first line of the program is kept when the option `$dump_header` is false.

## Pseudocode

```text
return _strip_lines(lines of raw_dump but the first, joined with '\n')   # (1)
```

## Steps

1. Split the text on newlines, skip the first line, whatever it contains, and strip the rest with `_strip_lines`.
