# alternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Creates the class of a frame that can take different forms: the `alternatives` are macros or frames (a string is a fixed macro, a nested list or tuple a sequence, a nested set an alternative), atomic and equally probable. A set is ordered by text or id, so that it is the same in every run. `A | B | C` is a shorthand for `alternative([A, B, C])`. At least one alternative is required.

`name` identifies the frame (names must be unique: see [`_add_to_directory`](_add_to_directory.md)); `max_instances` bounds the instances of the frame in a genome; `extra_parameters` and the keywords starting with `_` are made available to the frame and its successors; any other keyword fails a paranoia check.

## Pseudocode

```text
alts ← cook(cast_nested(a) for a in sorted_set(alternatives))      # [1]
extra ← cook_extra_parameters(extra_parameters, kwargs)            # [2]
assert alts is a non-empty collection of frames and macros         # [3]
T ← new class FrameAlternative with ALTERNATIVES, EXTRA, MAX       # [4]
    T.successors ← [random choice of ALTERNATIVES]                 # [4]
if max_instances: add the node check _check_instances_number       # [5]
name T (given name, or "FrameAlternative#")                        # [6]
add T to SE_DIRECTORY; return T                                    # [7]
```

## Implementation

```python
def alternative(
    alternatives: abc.Collection[FrameLike | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    # [step 1]
    # NOTE[CC]: a nested list or tuple is a sequence, a nested set an
    # alternative; a set is ordered by text or id (20-dec-2026)
    cooked_alternatives = cook_selement_list([_cast_nested(a) for a in _sorted_set(alternatives)])
    # [step 2]
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)
    # [step 3]
    assert check_valid_type(cooked_alternatives, abc.Collection)
    assert all(check_valid_types(a, FrameABC, Macro, subclass=True) for a in cooked_alternatives)
    assert check_valid_length(cooked_alternatives, 1)

    # [step 4]
    class T(FrameAlternative, FrameABC):
        ALTERNATIVES = tuple(cooked_alternatives)
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            return [rrandom.choice(T.ALTERNATIVES)]

    # [step 5]
    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))
    # [step 6]
    if name:
        T._patch_info(custom_class_id=name)
    else:
        T._patch_info(name="FrameAlternative#")
    # [step 7]
    _add_to_directory(T)
    return T
```
