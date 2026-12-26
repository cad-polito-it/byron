# _normalize_strip

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter_structural_global.py) |
| **Code time** | 26-Dec-2026 13:41:45 |
| **Commit** | [`3664876`](https://github.com/cad-polito-it/byron/commit/3664876699d2776f4e4a6012d809fba7ea3e01ff) *feat(framework)!: create new global reference targets only in bunches* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 14:04:09 |

## Overview

Checks the `strip` of [`frame_parameter`](frame_parameter.md) and of [`bnf`](../bnf/bnf.md), and reduces it to `None`, a string or a callable, so equal options get the same value and thus the same cached class: `True` becomes `' '`, and `False` becomes `None`. `' '` and `''` are the separators that join the tokens. `'sympy'` stays, unless SymPy is not installed (a user warning, and `None`). Any other string gets a user warning and `None`. A callable is returned as it is. The empty string is false: compare the result with `None`.

## Pseudocode

```text
assert strip is a bool, str, callable or ∅                             # [1]
if True: return ' '; if False or ∅: return ∅                           # [2]
if '' or ' ': return strip                                             # [3]
if 'sympy': if sympy is missing: warn, return ∅; else return 'sympy'   # [4]
if another string: warn; return ∅                                      # [5]
return strip                                                           # [6]
```

## Implementation

```python
def _normalize_strip(
    strip: bool | str | Callable[[str], str] | None,
) -> str | Callable[[str], str] | None:
    # [step 1]
    assert isinstance(strip, (bool, str)) or strip is None or callable(strip), (
        f"{PARANOIA_TYPE_ERROR}: invalid strip {strip!r}: expected a bool, a str, a callable or None"
    )
    # NOTE[GX]: a separator tells how the tokens are joined; `True` joined them
    # with nothing, `''` did not strip, and `'strip'` was an alias of `True`
    # (26-dec-2026)
    # [step 2]
    if strip is True:
        return ' '
    if strip is False or strip is None:
        return None
    # [step 3]
    if strip in ('', ' '):
        return strip
    # [step 4]
    if strip == 'sympy':
        if importlib.util.find_spec('sympy') is None:
            user_warning(
                "SymPy is not installed: expected the module 'sympy' for strip='sympy' — the tree is not stripped",
                stacklevel_offset=1,
            )
            return None
        return 'sympy'
    # [step 5]
    if isinstance(strip, str):
        user_warning(
            f"unknown strip {strip!r}: expected a bool, ' ', '', 'sympy', a callable or None — the tree is not stripped",
            stacklevel_offset=1,
        )
        return None
    # [step 6]
    return strip
```
