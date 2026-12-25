# alternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Creates the class of an element that can take different forms, atomic and equally probable. The alternative is of the same kind as its forms, and can be used wherever they can:

- only macros: a [`MacroAlternative`](../../classes/macro/MacroAlternative.md), i.e., a macro, a single node of the genome;
- only parameters: a [`ParameterAlternative`](../../classes/parameter/ParameterAlternative.md), i.e., a parameter of a macro;
- at least one frame: a [`FrameAlternative`](../../classes/frame/FrameAlternative.md), i.e., a frame, whose other forms may be macros.

Parameters cannot be mixed with macros or frames. A string is a fixed parameter next to parameters ([`as_parameter`](../parameter/as_parameter.md)), and a fixed macro otherwise; an alternative of strings only is thus an alternative of macros, and a debug hint suggests [`choice_parameter`](../parameter/choice_parameter.md), in case a parameter was meant. A set is ordered by text or id, so that it is the same in every run. `A | B | C` is a shorthand for `alternative([A, B, C])`, and `A | [B | C]` for `alternative([A, alternative([B, C])])`. At least one alternative is required.

`name` identifies the alternative (names must be unique: see [`_add_to_directory`](_add_to_directory.md)); `max_instances` bounds its instances in a genome; `extra_parameters` and the keywords starting with `_` are made available to it and its successors; any other keyword fails a paranoia check. An alternative of parameters accepts none of these options. Until 25-Dec-2026 the result was always a frame, and a parameter became a macro.

## Pseudocode

```text
elements ← _ungroup(a) for a in sorted_set(alternatives)           # [1]
assert elements is not empty                                       # [1]
if any element is a parameter:                                     # [2]
    assert all are parameters or strings, and there is no option   # [2]
    return _parameter_alternative(as_parameter(e) for e in elements)   # [2]
debug hint if all the elements are strings                         # [3]
alts ← cook(elements)                                              # [4]
extra ← cook_extra_parameters(extra_parameters, kwargs)            # [5]
assert alts is a collection of frames and macros                   # [6]
T ← _macro_alternative(...) if all macros else _frame_alternative(...)   # [7]
if max_instances: add the node check _check_instances_number       # [8]
name T (given name, "MacroAlternative#" or "FrameAlternative#")    # [9]
add T to SE_DIRECTORY; return T                                    # [10]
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
) -> type[SElement]:
    def _debug_hints() -> bool:
        if all(isinstance(a, str) for a in elements):
            syntax_warning_hint(
                "An alternative of strings is an alternative of macros"
                + f" — did you mean the parameter 'choice_parameter({elements!r})'?",
                stacklevel_offset=1,
            )
        return True

    # [step 1]
    # NOTE[CC]: the alternative is of the kind of its elements: it was always
    # a frame, which turned a parameter into a macro (25-dec-2026)
    elements = [_ungroup(a) for a in _sorted_set(alternatives)]
    assert check_valid_length(elements, 1)
    # [step 2]
    if any(isinstance(e, type) and issubclass(e, ParameterABC) for e in elements):
        assert all(isinstance(e, str) or issubclass(e, ParameterABC) for e in elements), (
            f"{PARANOIA_TYPE_ERROR}: alternative of parameters and other elements {elements!r}:"
            + " expected only parameters and strings"
            + " — write a parameter in a macro to mix it with macros or frames"
        )
        assert name is None and max_instances is None and not extra_parameters and not kwargs, (
            f"{PARANOIA_VALUE_ERROR}: alternative of parameters with options: expected only the alternatives"
            + " — set the options in the macro or in the frame that contains it"
        )
        return _parameter_alternative(tuple(as_parameter(e) for e in elements))
    # [step 3]
    assert _debug_hints()
    # [step 4]
    cooked_alternatives = cook_selement_list(elements)
    # [step 5]
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)
    # [step 6]
    assert check_valid_type(cooked_alternatives, abc.Collection)
    assert all(check_valid_types(a, FrameABC, Macro, subclass=True) for a in cooked_alternatives)
    # [step 7]
    macros = [a for a in cooked_alternatives if issubclass(a, Macro)]
    if len(macros) == len(cooked_alternatives):
        T = _macro_alternative(tuple(macros), cooked_extra_parameters, max_instances)
    else:
        T = _frame_alternative(tuple(cooked_alternatives), cooked_extra_parameters, max_instances)
    # [step 8]
    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))

    # [step 9]
    if name:
        T._patch_info(custom_class_id=name)
    else:
        T._patch_info(name="MacroAlternative#" if issubclass(T, Macro) else "FrameAlternative#")

    # [step 10]
    _add_to_directory(T)
    return T
```
