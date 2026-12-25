# frame_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 18-Dec-2026 19:31:01 |
| **Commit** | [`a2e29f8`](https://github.com/cad-polito-it/byron/commit/a2e29f80e5bd8fdd24dc6badaad6fa0f2ff55ea3) *fix: harden SymPy strip, shared values, Randy, references and names (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Class factory: returns the class of a parameter that writes a frame. The parameter unrolls an instance of `target_frame` (a frame, an alternative of macros, or the name of one of them) as a separate tree hung from `NODE_ZERO`, and references its root with a `LINK` edge, as a global reference does. In the phenotype the tree is not written on its own: its text, as a single string, takes the place of the placeholder of the parameter in the macro. Genetic operators change the nodes of the tree as any other node, while a mutation of the parameter replaces the tree, or changes it step by step (see [`_frame_parameter`](_frame_parameter.md)). Several frame parameters may share a tree. A frame may contain a frame parameter of itself, through its name, as a [`bnf`](../bnf/bnf.md) contains [`SELF`](../../classes/readymade_frames/SELF.md); the recursion must end on its own.

`creative_zeal` controls how eagerly a parameter avoids sharing: an integer adds that many creation slots, a float in `[0, 1]` is the probability of creating; with no tree to share it always creates. The default, 1.0, gives each parameter its own tree. `strip` tells how the text is processed: `True` or `'strip'` (default) dumps it with `$stripped`; `None`, `False` or `''` dumps it as it is; a callable is applied to the dump; `'sympy'` dumps it stripped, parses it as an expression with SymPy and writes it back (it may take very long with huge constant powers). Any other string, or `'sympy'` without SymPy, is ignored with a warning.

## Pseudocode

```text
assert target_frame is a frame, an alternative of macros or a name  # [1]
assert zeal is an int ≥ 0 or a float in [0, 1]                      # [2]
assert strip is a bool, str, callable or None                       # [3]
return _frame_parameter(target_frame, zeal, _normalize_strip(strip))   # [4]
```

## Implementation

```python
def frame_parameter(
    target_frame: str | type[FrameABC] | type[MacroAlternative],
    *,
    creative_zeal: int | float = 1.0,
    strip: bool | str | Callable[[str], str] | None = True,
) -> type[ParameterFrameABC]:
    # [step 1]
    # NOTE[CC]: an alternative of macros, which was a frame, is still accepted
    # (25-dec-2026)
    assert isinstance(target_frame, str) or (
        isinstance(target_frame, type) and issubclass(target_frame, (FrameABC, MacroAlternative))
    ), (
        f"{PARANOIA_TYPE_ERROR}: invalid target frame {target_frame!r}: expected a frame, an alternative of macros,"
        + " or the name of one of them"
    )
    # [step 2]
    assert (isinstance(creative_zeal, int) and creative_zeal >= 0) or (
        isinstance(creative_zeal, float) and 0.0 <= creative_zeal <= 1.0
    ), (
        f"{PARANOIA_VALUE_ERROR}: invalid creative zeal {creative_zeal!r}: expected an int >= 0 or a float in [0, 1]"
        + " — an int adds creation slots, a float is a probability"
    )
    # [step 3]
    assert isinstance(strip, (bool, str)) or strip is None or callable(strip), (
        f"{PARANOIA_TYPE_ERROR}: invalid strip {strip!r}: expected a bool, a str, a callable or None"
    )
    # [step 4]
    return _frame_parameter(target_frame, creative_zeal, _normalize_strip(strip))
```
