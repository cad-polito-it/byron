# _normalize_strip

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 20-Dec-2026 09:21:45 |
| **Commit** | [`3664876`](https://github.com/cad-polito-it/byron/commit/3664876699d2776f4e4a6012d809fba7ea3e01ff) *feat(framework)!: create new global reference targets only in bunches* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Reduces the `strip` of [`frame_parameter`](frame_parameter.md) to `None`, a name or a callable, so equal options get the same value and thus the same cached class: `True` becomes `'strip'`, and `False`, `None` and `''` become `None`. `'sympy'` stays, unless SymPy is not installed (a user warning, and `None`). Any other string gets a user warning and `None`. A callable is returned as it is.

## Pseudocode

```text
if True or 'strip': return 'strip'                      # [1]
if False, None or '': return ∅                          # [2]
if 'sympy': if sympy is missing: warn, return ∅; else return 'sympy'   # [3]
if another string: warn; return ∅                       # [4]
return strip                                            # [5]
```

## Implementation

```python
def _normalize_strip(strip):
    # [step 1]
    if strip is True or strip == 'strip':
        return 'strip'
    # [step 2]
    if strip is False or strip is None or strip == '':
        return None
    # [step 3]
    if strip == 'sympy':
        if importlib.util.find_spec('sympy') is None:
            user_warning(
                "SymPy is not installed: expected the module 'sympy' for strip='sympy' — the tree is not stripped",
                stacklevel_offset=1,
            )
            return None
        return 'sympy'
    # [step 4]
    if isinstance(strip, str):
        user_warning(
            f"unknown strip {strip!r}: expected True, 'strip', 'sympy', a callable or None — the tree is not stripped",
            stacklevel_offset=1,
        )
        return None
    # [step 5]
    return strip
```
