> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._simplify_with_sympy

Static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Simplifies the text of a packed tree as an expression, with SymPy, for `frame_parameter(strip='sympy')`. The text is parsed with `sympy.parsing.sympy_parser.parse_expr` (see https://docs.sympy.org/latest/modules/parsing.html). SymPy may give a meaning to some elements of the text: its own names, such as `I`, `E`, `S` or `N`, and the transformations of its parser, e.g., the power. So every name of the text is a symbol, and `^` is a power, not an exclusive or. A text that does not parse, such as a Python keyword, is returned as it is, with a warning. The result is a string, as the text of a packed tree is.

## Pseudocode

```text
names ← {t | t is a NAME token of text, not a keyword}                       # (1)
locals ← {n: Symbol(n) | n ∈ names}                                          # (1)
transformations ← standard transformations + convert_xor                     # (2)
return str(parse_expr(text, locals, transformations))                         # (3)
on any error: user_warning(…);  return text                                  # (4)
```

## Steps

1. Tokenize the text, and keep its names, except the Python keywords. Each name is a `Symbol` of the same name, so SymPy's own names (`I`, `E`, `S`, `N`, …) keep the meaning of the grammar, and `I*I` stays `I**2`.
2. Use the standard transformations of the parser, with `convert_xor`, so that `^` is a power, as it is in SymPy's expressions, and not an exclusive or, as it is in Python.
3. Parse the text, simplify it, and return it as a string, e.g., `x*x+x*x*(3+2)` becomes `6*x**2`. SymPy evaluates constant arithmetic exactly, so a tree with huge constant powers may take very long: `9**8**9` does not finish in two minutes on the development machine.
4. If the text does not parse, or tokenizing fails, log a warning with `user_warning`, which names the text and the error, and return the text unchanged. Before 18-Dec-2026 the error was raised out of `Individual.dump`, and stopped the run.
