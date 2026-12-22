# sequence

Factory function, defined in `src/byron/framework/framework.py`.

## Overview

Creates the class of a frame made of a fixed sequence of elements: each instance unrolls into all the elements of `seq`, in order. Strings become fixed macros named `Auto#n` (`as_macro`), whose braces are literal, and parameter classes one-parameter macros; a nested list or tuple becomes a sequence, and a nested set an alternative (since 20-Dec-2026). `A - B - C` is a shorthand for `sequence([A, B, C])` (`combine_elements`). The class can be named, limited to `max_instances` occurrences in an individual, and given extra parameters, inherited by its subtree, as keywords starting with `_` (e.g., `_text_after_macro=' '`) or in `extra_parameters`. The factory is not cached (known bug L15).

## Pseudocode

```text
S ← cook_selement_list([_cast_nested(e) for e ∈ seq])                   # (1)
X ← cook_extra_parameters(extra_parameters, kwargs)                     # (1)
class T(FrameSequence, FrameABC):                                       # (2)
    SEQUENCE ← tuple(S);  EXTRA_PARAMETERS ← X                    # (2)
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

1. Cast each nested container with `_cast_nested`, then normalize the elements with `cook_selement_list`. Unlike `alternative`, no further check is made, and an empty sequence is accepted. `kwargs`, the keywords the factory does not name, are cooked with `extra_parameters` by `cook_extra_parameters` (since 20-Dec-2026; before, they were ignored): those starting with `_` are extra parameters, e.g., `_order=1`, and any other one fails a paranoia check.
2. Create a new frame class with the elements, the extra parameters and the instance limit.
3. Its `successors` always returns the whole sequence, as a new list built from `SEQUENCE` at each call, so it follows the patches of `bnf`, which rewrites `SEQUENCE`.
4. With `max_instances`, add a node check that counts the nodes of this class in the genome.
5. Name the class: with `name`, the name is its id too; otherwise `SingleFrame#n` for one element, `FrameSequence#n` for more.
6. Register the class in `SE_DIRECTORY` with `_add_to_directory`, which raises `ByronError` if a frame with the same name is already there, with or without `-O`.
7. Return the class.
