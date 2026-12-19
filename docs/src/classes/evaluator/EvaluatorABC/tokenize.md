> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# EvaluatorABC.tokenize

Static method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Turns a dump into a single line of tokens: removes the header written by `MacroZero`, if the dump starts with it, splits the rest on white space (spaces, tabs and newlines), and joins the tokens with single spaces; e.g., a header followed by `(  1⏎+⏎x )⏎` gives `'( 1 + x )'`. The header is recognized by `_without_header`, so the first line of a dump without the header (`$dump_header` false, or `$stripped`) is kept. Useful when the tokens of a program matter but its layout does not, e.g., for an expression read by a parser.

## Pseudocode

```text
text ← _without_header(raw_dump)        # (1)
return ' '.join(text.split())           # (2)
```

## Steps

1. If the first line is the header of `MacroZero`, drop it; otherwise keep the dump as it is.
2. Split on any run of white space, which also drops the empty lines and the spaces at both ends, and join the tokens with single spaces.
