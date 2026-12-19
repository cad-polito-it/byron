> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# frame_parameter

Factory function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Returns the class of a frame parameter, a parameter whose value is the text of a whole frame. The parameter unrolls an instance of `target_frame` as a separate tree hung from `NODE_ZERO` and references its root with a `LINK` edge, as a global reference does; `Individual.dump` writes the text of that tree, as a single string, in place of the placeholder of the parameter, and not on its own. `target_frame` is a frame class or its name, which allows recursive frames, e.g., `alternative([...], name='expr')` with `frame_parameter('expr')`. `creative_zeal` controls how eagerly the parameter avoids sharing a tree with other frame parameters: an integer adds that many creation slots to the trees it may share, a float in `[0, 1]` is the probability of a new tree; the default, `1.0`, gives each parameter its own tree. A mutation with strength 1 replaces the tree with a new one, while a smaller strength changes a copy of it in a few steps (see `_frame_parameter`). `strip` tells how the text is processed: `True` or `'strip'` (the default) dumps the tree with the option `$stripped`; `None`, `False` or `''` dumps it as it is; a callable `f`, from `str` to `str`, gets the dump as it is and returns the text; `'sympy'` dumps the tree with `$stripped`, then writes the text simplified as an expression by SymPy (see `_simplify_with_sympy`, and https://docs.sympy.org/latest/modules/parsing.html, since SymPy may interpret some elements of the text). Any other string, or `'sympy'` without SymPy installed, is ignored, with a warning, as if it were `None`.

```python
cond = byron.f.bnf([[var], [var, op, byron.f.SELF]])
block = byron.f.bunch([assignment], size=(1, 5))
statement = byron.f.macro(
    'if {c} then\n{b}end',
    c=byron.f.frame_parameter(cond),
    b=byron.f.frame_parameter(block, strip=False),
)
```

## Pseudocode

```text
assert target_frame is a str or a subclass of FrameABC                              # (1)
assert creative_zeal is an int ≥ 0 or a float in [0, 1]                             # (1)
assert strip is a bool, a str, a callable or None                                   # (1)
return _frame_parameter(target_frame, creative_zeal, _normalize_strip(strip))       # (2)
```

## Steps

1. Check, with `assert`, that the target is a frame or a name, that the zeal is a number of creation slots or a probability, and that `strip` has a legal type. A macro is not accepted.
2. Reduce `strip` to `None`, `'strip'`, `'sympy'` or a callable with `_normalize_strip`, so that equal options give the same class, and return the cached class. The cache is typed, so an integer zeal of `1` (one creation slot) and a float zeal of `1.0` (always create) give two classes.
