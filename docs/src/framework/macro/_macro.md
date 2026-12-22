# _macro

Private function decorated with `@functools.lru_cache(maxsize=None, typed=True)`, defined in `src/byron/framework/macro.py`.

## Overview

Creates the class of a macro from its text, its parameters and its extra parameters, all given as hashable tuples. Thanks to the cache, the same arguments always return the same class, so writing the same macro twice in a grammar yields one class. `types`, the types of the values of the extra parameters, is used only in the key of the cache, since `typed` does not look inside a tuple: `_w=1` and `_w=1.0` are equal, but write different text. Before 17-Dec-2026 an untyped `@functools.cache` returned the first class created for both. The keyword `auto`, set only by `as_macro`, is part of the key too, so a string cast to a macro gets a class of its own, named `Auto#n`, distinct from the class of `macro()` with the same text. Unhashable extra parameters make the cache fail (L22).

## Pseudocode

```text
class M(Macro):                                                     # (1)
    TEXT ← text;  PARAMETERS ← dict(macro_parameters)               # (1)
    EXTRA_PARAMETERS ← dict(extra_parameters) or {}                 # (1)
    SAFE_FORMAT ← safe_format                                       # (1)
M._patch_info(name = 'Auto#' if auto, else 'Fixed#' if no macro_parameters, else 'User#')  # (2)
M.add_node_check(_check_parameters)                                # (3)
return M                                                           # (4)
```

## Steps

1. Create a new subclass of `Macro` with the text, the parameters, the extra parameters and the safe-format flag.
2. Name it `Auto#n` if it is the cast of a string (`auto`), `Fixed#n` if it has no parameters, `User#n` otherwise. Until 20-Dec-2026 the fixed macros were named `Text#n`, and strings were not told apart.
3. Add the node check that validates the values of its parameters.
4. Return the class. Macros are not added to `SE_DIRECTORY`.
