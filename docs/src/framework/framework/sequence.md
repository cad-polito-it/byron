> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# sequence

Factory function, defined in `src/byron/framework/framework.py`.

## Overview

Creates the class of a frame made of a fixed sequence of elements: each instance unrolls into all the elements of `seq`, in order. Strings and parameter classes are turned into macros. The class can be named, limited to `max_instances` occurrences in an individual, and given `extra_parameters` inherited by its subtree. The factory is not cached (known bug L15).

## Pseudocode

```text
S ← cook_selement_list(seq)                                             # (1)
class T(FrameSequence, FrameABC):                                       # (2)
    SEQUENCE ← tuple(S);  EXTRA_PARAMETERS ← dict(extra_parameters or {})  # (2)
    MAX_INSTANCES ← max_instances                                       # (2)
    successors: return list(SEQUENCE)                                   # (3)
if max_instances: T.add_node_check(_check_instances_number(max_instances))  # (4)
if name: T._patch_info(custom_class_id = name)                          # (5)
else if len(S) = 1: T._patch_info(name = 'SingleFrame#')                # (5)
else: T._patch_info(name = 'FrameSequence#')                            # (5)
_add_to_directory(T)                                                    # (6)
return T                                                                # (7)
```

## Steps

1. Normalize the elements with `cook_selement_list`. Unlike `alternative`, no further check is made, and an empty sequence is accepted.
2. Create a new frame class with the elements, a copy of the extra parameters and the instance limit. `kwargs` are ignored.
3. Its `successors` always returns the whole sequence, as a new list built from `SEQUENCE` at each call, so it follows the patches of `bnf`, which rewrites `SEQUENCE`.
4. With `max_instances`, add a node check that counts the nodes of this class in the genome.
5. Name the class: with `name`, the name is its id too; otherwise `SingleFrame#n` for one element, `FrameSequence#n` for more.
6. Register the class in `SE_DIRECTORY` with `_add_to_directory`, which raises `ByronError` if a frame with the same name is already there, with or without `-O`.
7. Return the class.
