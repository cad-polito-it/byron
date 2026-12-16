# EvaluatorABC._strip_lines

Static method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Strips the leading and trailing whitespace of each line of a text, drops the blank lines, and joins the others with newlines, with no final newline.

## Pseudocode

```text
return join([l.strip() for l in lines of text if l.strip() ≠ ''], '\n')   # (1)
```

## Steps

1. Split the text on newlines, keep the lines that are not blank, strip them, and join them with newlines.
