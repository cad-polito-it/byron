# _ungroup

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Takes the element out of a group in square brackets, e.g., `[A | B]`, a list of exactly one element; a group inside a group is opened too. A list of any other length, a tuple and a set fail a paranoia check that suggests the operators `|` and `+`, as they have no meaning inside a frame. Anything else is returned as it is, and checked by the factory. Used by [`alternative`](alternative.md), [`sequence`](sequence.md), [`bunch`](bunch.md), [`as_frame`](as_frame.md) and [`_operands`](_operands.md).

Until 25-Dec-2026 it was `_cast_nested`, which turned a nested list or tuple into a sequence, and a nested set into an alternative.

## Pseudocode

```text
if element is a list:                                            # [1]
    assert it holds exactly one element                          # [1]
    return _ungroup(that element)                                # [1]
assert element is not a tuple nor a set                          # [2]
return element                                                   # [3]
```

## Implementation

```python
def _ungroup(element: Any) -> Any:
    # [step 1]
    if isinstance(element, list):
        assert len(element) == 1, (
            f"{PARANOIA_VALUE_ERROR}: list of {len(element)} elements {element!r} inside the grammar:"
            + " expected one element, a nested group such as [A | B]"
            + " — write a sequence as 'A + B' and an alternative as 'A | B'"
        )
        (element,) = element
        return _ungroup(element)
    # [step 2]
    assert not isinstance(element, (tuple, set, frozenset)), (
        f"{PARANOIA_TYPE_ERROR}: invalid {type(element).__name__} {element!r} inside the grammar:"
        + " expected an element of the framework or a string"
        + " — write a sequence as 'A + B' and an alternative as 'A | B'"
    )
    # [step 3]
    return element
```
