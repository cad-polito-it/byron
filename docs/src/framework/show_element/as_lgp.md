# as_lgp

Function, defined in `src/byron/framework/show_element.py`, exported as `byron.f.as_lgp`.

## Overview

Draws an element of a grammar, or an individual, as a Linear Genetic Programming genome (see `Individual.as_lgp`). For an element, a random individual is generated with a fixed seed. Outside a notebook, the drawing is silently saved as `byron_lgp.svg` in the current directory, overwriting any previous one (W3).

## Pseudocode

```text
known_bug_warning(…)                                                               # (0)
I ← element if element is an Individual else _generate_random_individual(element, seed)  # (1)
if notebook_mode: return I.as_lgp()                                                      # (2)
return I.as_lgp('byron_lgp.svg')                                                         # (3)
```

## Steps

0. Warn, with `known_bug_warning` (a `ByronKnownBugWarning`), that `as_lgp` has known bugs and should not be used (since 20-Dec-2026). The warning is shown every time the call site is reached for the first time, with `-O` too.
1. Use the individual, or generate one from the element with seed 42 by default.
2. In a notebook, draw it inline.
3. Otherwise save the figure to `byron_lgp.svg`. Both calls return `None`.
