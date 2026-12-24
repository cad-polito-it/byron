# global_reference

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter_structural_global.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter_structural_global.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Creates a structural parameter that references an element anywhere in the genome: a macro, or the first macro of an instance of a frame, of the given class (or the class with the given name). With `creative_zeal`, new targets are created: new macros in the bunches that can hold them, new frames as trees hung from `NODE_ZERO`. An integer zeal adds that many chances to create to the existing targets; a float in `[0, 1]` is the probability of creating.

`first_macro` tells whether only the first macro of each instance of a frame is a target (by default true for a frame, meaningless for a macro: asking for it with a macro fails a paranoia check). `scope` restricts the targets, and the bunches where new ones are created, to the subtree of an enclosing frame: an integer counts the enclosing frames from the nearest (0) and stops at the outermost; a name or a class picks the nearest frame of that class, and without one the reference fails. A hint suggests defining a bunch that can hold new macros of a macro target. The work is done by [`_global_reference`](_global_reference.md).

## Pseudocode

```text
assert zeal is an int or a float in [0, 1]                           # [1]
macro ← _macro_target(target_frame); assert not (macro and first_macro)   # [2]
assert the hint about a bunch for new macros                         # [3]
first_macro ← ∅ or bool(first_macro)                                 # [4]
assert scope is ∅, an int ≥ 0, a name or a frame class              # [5]
return _global_reference(target_frame, first_macro, zeal, scope)     # [6]
```

## Implementation

```python
def global_reference(target_frame, *, creative_zeal=1, first_macro=None, scope=None):
    def _debug_hints() -> bool:
        # a bunch defined later is fine: this is just a suggestion
        if macro is not None and not any(issubclass(b, MacroBunch) and macro in b.POOL for b in SE_DIRECTORY):
            syntax_warning_hint(
                f"New targets are created in macro bunches that can contain a {macro!r} — define one with 'size=(0, 42, 0)'",
                stacklevel_offset=1,
            )
        return True

    # [step 1]
    assert isinstance(creative_zeal, int) or 0.0 <= creative_zeal <= 1.0, ...
    # [step 2]
    # NOTE[CC]: a name is checked here only if it already names a macro
    # (19-dec-2026)
    macro = _macro_target(target_frame)
    assert macro is None or not first_macro, ...
    # [step 3]
    assert _debug_hints()
    # [step 4]
    # NOTE[CC]: `None` is resolved by the class at use (20-dec-2026)
    first_macro = None if first_macro is None else bool(first_macro)
    # [step 5]
    # NOTE[CC]: a scope, by level, by name or by class (20-dec-2026)
    assert (
        scope is None
        or (isinstance(scope, int) and not isinstance(scope, bool) and scope >= 0)
        or isinstance(scope, str)
        or (isinstance(scope, type) and issubclass(scope, FrameABC))
    ), ...
    # [step 6]
    return _global_reference(
        target_frame=target_frame, first_macro=first_macro, creative_zeal=creative_zeal, scope=scope
    )
```
