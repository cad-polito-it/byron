# sequence

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Creates the class of a frame that is a fixed sequence of macros and frames (a string is a fixed macro, and a nested list of one element is that element, see [`_ungroup`](_ungroup.md)). Options are as for [`alternative`](alternative.md). An unnamed frame is called `SingleFrame#` if it has one element, `FrameSequence#` otherwise. `A + B + C` is a shorthand for `sequence([A, B, C])`.

## Pseudocode

```text
seq ← cook(_ungroup(e) for e in seq)                          # [1]
extra ← cook_extra_parameters(extra_parameters, kwargs)       # [2]
T ← new class FrameSequence with SEQUENCE, EXTRA, MAX         # [3]
    T.successors ← list(SEQUENCE)                             # [3]
if max_instances: add the node check                          # [4]
name T: given | "SingleFrame#" if one element | "FrameSequence#"   # [5]
add T to SE_DIRECTORY; return T                               # [6]
```

## Implementation

```python
def sequence(
    seq: abc.Sequence[FrameLike | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    # [step 1]
    cooked_seq = cook_selement_list([_ungroup(e) for e in seq])
    # [step 2]
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)

    # [step 3]
    class T(FrameSequence, FrameABC):
        __slots__ = []  # Preventing the automatic creation of __dict__

        SEQUENCE = tuple(cooked_seq)
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            return list(T.SEQUENCE)

    # [step 4]
    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))

    # [step 5]
    if name:
        T._patch_info(custom_class_id=name)
    elif len(cooked_seq) == 1:
        T._patch_info(name="SingleFrame#")
    else:
        T._patch_info(name="FrameSequence#")

    # [step 6]
    _add_to_directory(T)
    return T
```
