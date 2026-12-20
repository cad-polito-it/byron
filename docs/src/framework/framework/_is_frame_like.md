# _is_frame_like

Function, defined in `src/byron/framework/framework.py`.

## Overview

Tells whether an object can be an operand of `|` and `-` in the notation for frames (`combine_elements`): a string, a list, a tuple, a set, or a class of a macro or a frame. The abstract classes `SElement`, `Macro`, `FrameABC`, `MacroZero` and `SELF` are excluded, so that annotations such as `SElement | None` are still union types. Added on 20-Dec-2026.

## Pseudocode

```text
if element is a str, list, tuple, set or frozenset: return True  # (1)
return element is a subclass of Macro or FrameABC                # (2)
       and element ∉ _ABSTRACT_ELEMENTS                          # (2)
```

## Steps

1. Accept strings and containers, which the factories cast.
2. Accept a class of a macro or a frame, unless it is one of the abstract classes in `_ABSTRACT_ELEMENTS`, compared by identity.
