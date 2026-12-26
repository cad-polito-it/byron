# frame_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter_structural_global.py) |
| **Code time** | 26-Dec-2026 13:41:45 |
| **Commit** | [`a2e29f8`](https://github.com/cad-polito-it/byron/commit/a2e29f80e5bd8fdd24dc6badaad6fa0f2ff55ea3) *fix: harden SymPy strip, shared values, Randy, references and names (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 14:04:09 |

## Overview

Class factory: returns the class of a parameter that writes a frame. The parameter unrolls an instance of `target_frame` (a frame, an alternative of macros, or the name of one of them) as a separate tree hung from `NODE_ZERO`, and references its root with a `LINK` edge, as a global reference does. In the phenotype the tree is not written on its own: its text, as a single string, takes the place of the placeholder of the parameter in the macro. Genetic operators change the nodes of the tree as any other node, while a mutation of the parameter replaces the tree, or changes it step by step (see [`_frame_parameter`](_frame_parameter.md)). Several frame parameters may share a tree. A frame may contain a frame parameter of itself, through its name, as a [`bnf`](../bnf/bnf.md) contains [`SELF`](../../classes/readymade_frames/SELF.md); the recursion must end on its own.

`creative_zeal` controls how eagerly a parameter avoids sharing: an integer adds that many creation slots, a float in `[0, 1]` is the probability of creating; with no tree to share it always creates. The default, 1.0, gives each parameter its own tree. `strip` tells how the text is processed: `True` (default) or `' '` joins the texts of the macros with one space; `''` joins them with nothing; `None` or `False` dumps the tree as it is; a callable is applied to the dump; `'sympy'` joins the texts with one space, parses the result as an expression with SymPy and writes it back (it may take very long with huge constant powers). Any other string, or `'sympy'` without SymPy, is ignored with a warning. A [`bnf`](../bnf/bnf.md) has a `strip` of its own, applied before this one; with `''`, a rule that would join its tokens with a space joins them with nothing. (Until 26-Dec-2026, `True` joined the texts with nothing, and `''` was the same as `None`.)

## Pseudocode

```text
assert target_frame is a frame, an alternative of macros or a name  # [1]
assert zeal is an int ≥ 0 or a float in [0, 1]                      # [2]
return _frame_parameter(target_frame, zeal, _normalize_strip(strip))   # [3]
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
    # NOTE[GX]: an alternative of macros, which was a frame, is still accepted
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
    return _frame_parameter(target_frame, creative_zeal, _normalize_strip(strip))
```
