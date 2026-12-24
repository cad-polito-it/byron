# as_macro

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/macro.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/macro.py) |
| **Code time** | 20-Dec-2026 13:27:14 |
| **Commit** | [`567324f`](https://github.com/cad-polito-it/byron/commit/567324fc18f68c0362ff126897557c7f72ed00d2) *feat(framework): cast strings to macros with safe format* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Casts a string to a fixed macro, and returns a macro class as it is. A string becomes a macro without parameters, with the string as its text, named `Auto#n`; like any macro, it can be the target of a global reference. Braces are literal, e.g., `'func main() {'`: the macro uses safe format, so only a placeholder that names an extra parameter or an option, such as the node, is replaced. Equal strings give the same class. Used by [`as_frame`](../framework/as_frame.md), [`bunch`](../framework/bunch.md) and [`cook_selement_list`](../utilities/cook_selement_list.md).

## Pseudocode

```text
if element is a string: return _macro(element, safe_format=⊤, auto=⊤)   # [1]
assert element is a Macro class; return element                        # [2]
```

## Implementation

```python
def as_macro(element: MaybeMacro) -> type[Macro]:
    if isinstance(element, str):
        # [step 1]
        # NOTE[CC]: safe format, braces in a cast string need no doubling
        # (20-dec-2026)
        return _macro(element, (), (), (), True, auto=True)
    # [step 2]
    assert check_valid_types(element, Macro, subclass=True)
    return element
```
