# global_reference

> **OUTDATED:** the code changed after this note was written. Run `/describe-function global_reference` to update it.

Factory function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Returns the class of a global reference, a parameter that points to a macro inside an instance of `target_frame` anywhere in the genome, such as a subroutine call. `target_frame` is a frame class or its name, or a macro class: then a new target is created only in a bunch of the individual whose pool contains the macro, and `first_macro` must not be true. `first_macro=True` restricts the targets to the first macro of each instance of the frame, `first_macro=False` allows any macro inside it, and the default, `None`, means the default of the kind of target: true for a frame, meaningless for a macro (since 20-Dec-2026; before, the default was false). Every macro is a valid target, those cast from strings too; `creative_zeal` controls how eagerly new targets are created: an integer adds that many creation slots to the candidates, a float in `[0, 1]` is the probability of forcing a creation. `scope` (since 20-Dec-2026) restricts the targets, and the bunches where new ones are created, to the subtree of an enclosing frame: an integer counts the frames that enclose the macro of the reference, from the nearest, which is 0, and stops at the outermost; a name or a frame class picks the nearest enclosing frame of that class, and without one the reference fails. A class can never enclose the reference, since a frame class is created after the elements it contains: in practice, a scope is a level or a name. `None`, the default, means no restriction.

## Pseudocode

```text
assert creative_zeal is an int or 0 ≤ creative_zeal ≤ 1                                      # (1)
M ← _macro_target(target_frame)                                                               # (2)
assert M is None or not first_macro                                                           # (2)
if M ≠ None and no macro bunch of SE_DIRECTORY has M in its pool: hint                       # (3)
F ← None if first_macro is None else bool(first_macro)                                       # (4)
assert scope is None, an int ≥ 0 (not a bool), a str or a frame class                       # (5)
return _global_reference(target_frame, first_macro = F, creative_zeal, scope)                 # (6)
```

## Steps

1. Check, with an `assert`, that the zeal is an integer or a probability.
2. In paranoia mode, if the target is a macro (`_macro_target`), check that `first_macro` is not true: every macro is an instance of its own, so the option means nothing. A name that does not name a macro yet is checked again by `mutate`.
3. In paranoia mode, if the target is a macro that no macro bunch defined so far holds in its pool, show a friendly hint (`syntax_warning_hint`, a `ByronFriendlyWarning`): new targets are created only in such a bunch. The bunch may be defined later, and then everything works: the hint is only a suggestion.
4. `first_macro=None` is passed on as it is, and the class resolves it when used (`_first_macro`), since a name may name an element defined later; any other value is cast to `bool`.
5. In paranoia mode, check the type of `scope`.
6. Return the cached class: the scope is part of the key of the cache, and of the name of the class (e.g., `GlobalReference[Macro❬User#1❭ @1]`).
