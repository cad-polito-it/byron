# _draw_form

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:22 |

## Overview

Draws the form of an alternative of macros ([`MacroAlternative`](../../classes/macro/MacroAlternative.md)) uniformly among the given ones, and, if the form is an alternative too, the form of that one among all of its own, recursively. It draws only the forms: the parameters are added by [`_add_parameters`](_add_parameters.md). Used by [`_unroll_macro`](_unroll_macro.md), with all the forms, and by [`change_macro_form`](change_macro_form.md), without the current one.

## Implementation

```python
def _draw_form(alternative: MacroAlternative, forms: Sequence[type[Macro]]) -> None:
    alternative.form = rrandom.choice(forms)()
    if isinstance(alternative.form, MacroAlternative):
        _draw_form(alternative.form, alternative.form.ALTERNATIVES)
```
