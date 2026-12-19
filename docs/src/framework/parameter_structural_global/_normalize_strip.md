> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _normalize_strip

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Reduces the `strip` argument of `frame_parameter` to one of four values, `None`, `'strip'`, `'sympy'` or a callable, so that equal options give the same class from the cache of `_frame_parameter`: `True` and `'strip'` are the same option, as are `None`, `False` and `''`. An unknown string is ignored with a warning, and so is `'sympy'` if SymPy is not installed: the missing module is reported when the grammar is defined, not at the first dump.

## Pseudocode

```text
if strip is True or strip = 'strip': return 'strip'                          # (1)
if strip is False or None or strip = '': return None                         # (2)
if strip = 'sympy':                                                          # (3)
    if sympy is not installed: user_warning(no SymPy);  return None          # (3)
    return 'sympy'                                                           # (3)
if strip is a str: user_warning(unknown strip);  return None                 # (4)
return strip                                                                 # (5)
```

## Steps

1. `True` and `'strip'` dump the tree with the option `$stripped`.
2. `None`, `False` and the empty string dump it as it is.
3. `'sympy'` needs the module `sympy`, which is an optional dependency, installed with `byron[all]`: it is looked up with `importlib.util.find_spec`, without importing it. If it is missing, warn with `user_warning`, pointing at the call of `frame_parameter`, and treat the option as `None`.
4. Any other string is a likely typo: warn with `user_warning`, pointing at the call of `frame_parameter`, and treat it as `None`.
5. Anything else is a callable, as checked by `frame_parameter`, and is returned as it is.
