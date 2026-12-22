# as_macro

Function, defined in `src/byron/framework/macro.py`.

## Overview

Casts a string to a macro: wherever a factory needs a macro, it accepts a `MaybeMacro`, a macro class or a string, and calls `as_macro`. A string becomes a fixed macro, without parameters, whose text is the string, named `Auto#n`, which can be the target of a global reference like any other macro. Its braces are literal (since 20-Dec-2026): the class has `SAFE_FORMAT`, so `Macro.dump` replaces only a placeholder `{name}` that names a key of the value bag, an extra parameter or an option such as `{_node}`, and leaves every other brace, {% raw %}`{{`{% endraw %} included, as written. Equal strings give the same class, which differs from the class that `macro()` gives for the same text. A macro class is returned as it is. Used by `cook_selement_list` (thus by `sequence`, `alternative` and `bnf`) and by `bunch`, for its pool. Added on 20-Dec-2026.

## Pseudocode

```text
if element is a str:                                                           # (1)
    return _macro(element, (), (), (), True, auto = True)                     # (1)
assert element is a macro class                                                # (2)
return element                                                                 # (2)
```

## Steps

1. For a string, return the cached class of a fixed macro with that text, no extra parameter and `safe_format` true, so that its braces need no doubling; `auto` makes `_macro` name it `Auto#n`, and keeps it apart from the class of `macro()` with the same text in the cache.
2. Otherwise, in paranoia mode, check that the element is a macro class, and return it unchanged.
