> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# alternative

Factory function, defined in `src/byron/framework/framework.py`.

## Overview

Creates the class of a frame that takes one of several forms: each instance unrolls into a single element, drawn uniformly at random from `alternatives` (frames or macros; strings and parameter classes are turned into macros). The class can be named, limited to `max_instances` occurrences in an individual, and given `extra_parameters` inherited by its subtree. Unlike `macro`, the factory is not cached: every call creates a new class (known bug L15).

## Pseudocode

```text
A ← cook_selement_list(alternatives)                                   # (1)
assert A is a non-empty Collection of frame or macro classes           # (2)
class T(FrameAlternative, FrameABC):                                   # (3)
    ALTERNATIVES ← tuple(A);  EXTRA_PARAMETERS ← dict(extra_parameters or {})  # (3)
    MAX_INSTANCES ← max_instances                                      # (3)
    successors: return [choice(ALTERNATIVES)]                          # (4)
if max_instances: T.add_node_check(_check_instances_number(max_instances))  # (5)
if name: T._patch_info(custom_class_id = name)                         # (6)
else: T._patch_info(name = 'FrameAlternative#')                        # (6)
_add_to_directory(T)                                                   # (7)
return T                                                               # (8)
```

## Steps

1. Normalize the alternatives with `cook_selement_list`: strings become text macros, parameter classes become one-parameter macros.
2. In paranoia mode, check that they form a collection of at least one frame or macro class.
3. Create a new frame class with the alternatives, a copy of the extra parameters, and the instance limit. `kwargs` are accepted and ignored.
4. Its `successors` draws one alternative uniformly with `rrandom.choice`, each time a node is unrolled.
5. With `max_instances`, add a node check that counts the nodes of this class in the genome.
6. Name the class: with `name`, the name becomes its id as well (`Frame❰name❱`), so it can be referenced as a string; otherwise it gets an automatic numbered name (`Frame❬FrameAlternative#1❭`).
7. Register the class in `SE_DIRECTORY` with `_add_to_directory`, which raises `ByronError` if a frame with the same name is already there, with or without `-O`.
8. Return the class.
