# _describe

Private function, defined in `src/byron/framework/signature.py`.

## Overview

Describes an element as a JSON-able dictionary that does not depend on the process: its kind and the attributes that define it, with other elements referred to by number through `ref`. Elements of unknown kind are described by their class path; a user-defined element can provide its own JSON-able description in a `SIGNATURE` attribute.

## Pseudocode

```text
macro:            kind, text, parameters {name: ref}, safe_format              # (1)
sequence:         kind, children [ref]                                         # (1)
alternative:      kind, alternatives [ref]                                     # (1)
macro/frame bunch: kind, pool [ref], size, separator                           # (1)
local reference:  kind, backward, loop, forward                                # (2)
frame parameter:  kind, target ref, creative_zeal, strip                       # (2)
global reference: kind, target ref, first_macro, creative_zeal, scope if any   # (2)
shared:           kind, wraps ref                                              # (2)
numeric:          kind, type, min, max, sigma if float                         # (2)
float array:      kind, range, length, sep, sigma                              # (2)
array:            kind, symbols or range, length, sep                          # (2)
choice:           kind, alternatives                                           # (2)
counter:          kind                                                         # (2)
otherwise:        kind 'custom', class path                                    # (3)
if macro or frame: extra_parameters                                            # (4)
if frame: max_instances                                                        # (4)
forced_parent ← ref or None;  checks ← [_describe_callable(c) for c in NODE_CHECKS]  # (5)
if element has SIGNATURE: signature ← _jsonable(SIGNATURE)                     # (6)
return the dictionary                                                          # (7)
```

## Steps

1. For macros and frames, record what defines their structure; the pool of a bunch keeps its repetitions, so weights matter.
2. For parameter classes, recognize the kind from the attributes set by the factories (`BACKWARD`, `TARGET_FRAME`, `WRAPPED`, `DIGITS`, `RANGE`, `ALTERNATIVES`, `COUNTER`), or from their ABC (`ParameterIntegerABC`, `ParameterFloatABC`, `ParameterFloatArrayABC`), and record their definition. Integers and floats share the kind `numeric`, so the signatures of integers did not change when the two got an ABC each (22-Dec-2026); floats add their initial `sigma`. Float arrays are recognized before arrays. Frame parameters (`ParameterFrameABC`) are recognized before global references, since they have a `TARGET_FRAME` too. A zeal of `1` and one of `1.0` give different descriptions, since JSON writes them differently. Choice alternatives are made JSON-able. The `scope` of a global reference is recorded only when it is given (a name, a level, or the number of a frame class), so that grammars without scopes keep their signature; before 20-Dec-2026 it was not recorded at all, and two grammars that differed only in their scopes had the same signature.
3. Describe anything else as `custom` with its module and qualified name.
4. Add the extra parameters of macros and frames, and the instance limit of frames.
5. Add the forced parent, by number, and the node checks, by name and, for partials, by their keyword arguments.
6. Add the user-provided `SIGNATURE`, if any.
7. Return the description.
