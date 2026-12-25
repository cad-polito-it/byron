# MacroAlternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/macro.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:51 |

## Overview

A macro that takes one of several forms, its `ALTERNATIVES`, which are macros too, possibly alternatives. The classes are made by [`alternative`](../../framework/framework/alternative.md), when all the forms are macros. It derives from [`Macro`](Macro.md) and is one node of the genome, so a bunch with an alternative in its pool is still a macro bunch, and all the operators for macros work on it. An instance holds its current form, and takes from it the text, the parameters, the extra parameters, the checks and the dump.

The attributes `TEXT`, `PARAMETERS`, `EXTRA_PARAMETERS` and `SAFE_FORMAT`, which a plain macro has in its class, depend on the form: they are properties of the instance, so the code that reads them must have an instance. At class level the extra parameters given to `alternative` are in `OWN_EXTRA_PARAMETERS`. The form is drawn when the node is created ([`_draw_form`](../../operators/graph_tools/_draw_form.md)), and changed only by [`change_macro_form`](../../operators/graph_tools/change_macro_form.md); a reference to a macro `M1` also finds the alternatives that are now in the form `M1` ([`_faces`](../../tools/selector/_faces.md)). Until 25-Dec-2026 an alternative of macros was a [`FrameAlternative`](../frame/FrameAlternative.md), a frame node with a macro child.

## \_\_init\_\_

Calls the parent constructor, and leaves the form unset.

## form

A property: the current form, an instance of one of the `ALTERNATIVES`; a paranoia check fails if it is not set. The setter checks that the class of the new form is one of them.

## faces

A property: the alternative, its current form, and the forms nested in it, from the outermost. The last one is a plain macro.

```python
@property
def faces(self) -> list[Macro]:
    form = self.form
    return [self, *(form.faces if isinstance(form, MacroAlternative) else [form])]
```

## form\_path

A property: the indexes of the current forms in the `ALTERNATIVES` of each level, from the outermost, e.g., `[1, 0]` for the first form of a nested alternative that is the second form of this one. It is how a form is saved in JSON, copied, and compared.

```python
@property
def form_path(self) -> list[int]:
    levels = self.faces
    return [
        alternative.ALTERNATIVES.index(type(form))
        for alternative, form in zip(levels, levels[1:])
        if isinstance(alternative, MacroAlternative)
    ]
```

## form\_path (setter)

Rebuilds the forms from their indexes, recursively.

### Pseudocode

```text
index, inner ← path                                              # [1]
form ← new instance of ALTERNATIVES[index]                       # [2]
if the form is an alternative: its form_path ← inner             # [3]
```

### Implementation

```python
@form_path.setter
def form_path(self, path: Sequence[int]) -> None:
    # [step 1]
    index, *inner = path
    # [step 2]
    self.form = self.ALTERNATIVES[index]()
    # [step 3]
    if isinstance(self.form, MacroAlternative):
        self.form.form_path = inner
```

## TEXT

A property: the template of the current form.

## PARAMETERS

A property: the dictionary of the parameter classes of the current form.

## EXTRA\_PARAMETERS

A property: the extra parameters of the alternative (`OWN_EXTRA_PARAMETERS`) and those of the current form, which win.

```python
@property
def EXTRA_PARAMETERS(self) -> dict[str, Any]:
    return self.OWN_EXTRA_PARAMETERS | self.form.EXTRA_PARAMETERS
```

## SAFE\_FORMAT

A property: the flag of the current form.

## text

A property: the template of the current form, as `TEXT`.

## shannon

A property: the symbols for the entropy of the population, i.e., the hash of the class of the alternative and the symbols of the current form.

## is\_valid

Runs the checks of the alternative, then those of the current form.

```python
def is_valid(self, node: NodeReference | None = None) -> bool:
    return super().is_valid(node) and self.form.is_valid(node)
```

## dump

Delegates to the current form.
