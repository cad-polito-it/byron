# frame_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 20-Dec-2026 22:14:22 |
| **Commit** | [`87a36b1`](https://github.com/cad-polito-it/byron/commit/87a36b1aef4cf4210f81d3e1851f0d13f981bb06) *feat(framework): scope global references to an enclosing frame* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Class factory: returns the class of a parameter that writes a frame. The parameter unrolls an instance of `target_frame` (a frame, or its name) as a separate tree hung from `NODE_ZERO`, and references its root with a `LINK` edge, as a global reference does. In the phenotype the tree is not written on its own: its text, as a single string, takes the place of the placeholder of the parameter in the macro. Genetic operators change the nodes of the tree as any other node, while a mutation of the parameter replaces the tree, or changes it step by step (see [`_frame_parameter`](_frame_parameter.md)). Several frame parameters may share a tree. A frame may contain a frame parameter of itself, through its name, as a [`bnf`](../bnf/bnf.md) contains [`SELF`](../../classes/readymade_frames/SELF.md); the recursion must end on its own.

`creative_zeal` controls how eagerly a parameter avoids sharing: an integer adds that many creation slots, a float in `[0, 1]` is the probability of creating; with no tree to share it always creates. The default, 1.0, gives each parameter its own tree. `strip` tells how the text is processed: `True` or `'strip'` (default) dumps it with `$stripped`; `None`, `False` or `''` dumps it as it is; a callable is applied to the dump; `'sympy'` dumps it stripped, parses it as an expression with SymPy and writes it back (it may take very long with huge constant powers). Any other string, or `'sympy'` without SymPy, is ignored with a warning.

## Pseudocode

```text
assert target_frame is a frame class or a name                      # [1]
assert zeal is an int ≥ 0 or a float in [0, 1]                      # [2]
assert strip is a bool, str, callable or None                       # [3]
return _frame_parameter(target_frame, zeal, _normalize_strip(strip))   # [4]
```

## Implementation

```python
def frame_parameter(target_frame, *, creative_zeal=1.0, strip=True):
    # [step 1]
    assert isinstance(target_frame, str) or (isinstance(target_frame, type) and issubclass(target_frame, FrameABC)), ...
    # [step 2]
    assert (isinstance(creative_zeal, int) and creative_zeal >= 0) or (
        isinstance(creative_zeal, float) and 0.0 <= creative_zeal <= 1.0
    ), ...
    # [step 3]
    assert isinstance(strip, (bool, str)) or strip is None or callable(strip), ...
    # [step 4]
    return _frame_parameter(target_frame, creative_zeal, _normalize_strip(strip))
```
