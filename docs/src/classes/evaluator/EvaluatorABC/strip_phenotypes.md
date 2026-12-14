# EvaluatorABC.strip_phenotypes

Static method of `EvaluatorABC`, defined in `/src/byron/classes/evaluator.py`.

## Overview

Compacts a phenotype: drops its first line (the header written by `MacroZero`), strips each line, and drops the empty ones. The docstrings say that the lines are joined with spaces into a single line, but they are joined with newlines, as the tests expect (known bug L15).

## Pseudocode

```text
lines ← []                                         # (1)
for l in lines of raw_dump, but the first:         # (1)
    if l.strip() is not empty: lines += [l.strip()] # (2)
return join(lines, '\n')                           # (3)
```

## Steps

1. Split the text on newlines and skip the first line, whatever it contains.
2. Keep the other lines, stripped of leading and trailing whitespace, unless they are blank.
3. Join them with newlines; there is no final newline.
