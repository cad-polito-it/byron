# cook_selement_list

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/utilities.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/utilities.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Turns a sequence of elements into a list of classes that a frame can hold: a string becomes a fixed macro ([`as_macro`](../macro/as_macro.md)), a parameter class becomes a macro `{p}` that just writes it, and frames and macros are kept. Anything else fails a paranoia check. Used by [`alternative`](../framework/alternative.md) and [`sequence`](../framework/sequence.md).

## Pseudocode

```text
assert raw_se_list is a Sequence                               # [1]
for e in raw_se_list:                                          # [2]
    assert e is a string or a frame, macro or parameter class  # [2]
    string → as_macro(e); parameter class → macro("{p}", p=e)  # [3]
    append e                                                   # [4]
return the list                                                # [5]
```

## Implementation

```python
def cook_selement_list(raw_se_list: Sequence[type[SElement | ParameterABC] | MaybeMacro]) -> list[type[SElement]]:
    # [step 1]
    assert check_valid_type(raw_se_list, abc.Sequence)
    cooked_se_list = list()
    for e in raw_se_list:
        # [step 2]
        assert isinstance(e, str) or check_valid_types(e, FrameABC, Macro, ParameterABC, subclass=True)
        # [step 3]
        if isinstance(e, str):
            e = as_macro(e)  # NOTE[CC]: a fixed macro named Auto#n (20-dec-2026)
        elif issubclass(e, ParameterABC):
            e = macro("{p}", p=e)
        # [step 4]
        cooked_se_list.append(e)
    # [step 5]
    return cooked_se_list
```
