# bunch

Factory function, defined in `src/byron/framework/framework.py`.

## Overview

Creates the class of a frame holding a variable number of elements drawn from a pool, where a string stands for a fixed macro (`as_macro`, since 20-Dec-2026): a `MacroBunch` if the pool holds macros only, a `FrameBunch` otherwise; in a pool that mixes them, each macro becomes a sequence of one macro (`as_frame`, since 20-Dec-2026). A nested list or tuple in the pool is a sequence, a nested set an alternative, and a pool given as a set is ordered the same in every run. `size` is the number of elements, an `int` or a half-open range `(min, max)`, optionally with a third value for the initial size; `weights` make some elements more likely, and `separator` is printed between the elements. Extra parameters, inherited by the subtree, are given as keywords starting with `_` or in `extra_parameters`. A node check enforces the size range. The factory is not cached (known bug L15).

## Pseudocode

```text
assert size is an int or a Collection                                         # (1)
if pool is a str or a macro class: pool ← [pool]                              # (2)
pool ← [as_macro(e) if e is a str else _cast_nested(e) | e ∈ _sorted_set(pool)]  # (2)
if pool holds frames and macros: pool ← [as_frame(e) if e is a macro else e | e ∈ pool]  # (2)
assert pool is empty or holds an element class;  len(pool) ≥ 1                # (2)
if size is an int: size ← (size, size + 1)                                    # (3)
assert len(size) ∈ {2, 3};  0 ≤ size[0] < size[1];  size[0] ≤ size[2] < size[1]  # (3)
assert hints()                                                                # (4)
X ← cook_extra_parameters(extra_parameters, kwargs)                           # (4)
if weights is None: weights ← [1, …, 1] else assert len(weights) = len(pool)  # (5)
kind ← MacroBunch if all pool are macros, FrameBunch if all are frames, else fail  # (6)
class T(kind, FrameABC):                                                      # (7)
    SIZE ← size;  POOL ← each element of pool repeated by its weight          # (7)
    EXTRA_PARAMETERS ← X;  MAX_INSTANCES, SEPARATOR ← …                       # (7)
    successors:                                                               # (8)
        n ← size[2] if len(size) = 3 else random_int(SIZE[0], SIZE[1])        # (8)
        return [choice(POOL) for _ in 1 … n]                                  # (8)
T.add_node_check(_check_out_degree(size[0], size[1]))                         # (9)
if max_instances: T.add_node_check(_check_instances_number(max_instances))    # (9)
name T: custom name, or Single…#, …Array# or …Bunch#                          # (10)
_add_to_directory(T)                                                          # (11)
return T                                                                      # (12)
```

## Steps

1. In paranoia mode, check the type of `size`.
2. Accept a single macro class, or a single string, as a pool of one; a string is checked before anything else, since a `str` is a collection too. Cast every string of the pool to a fixed macro named `Auto#n`, whose braces are literal, with `as_macro`, and every nested container with `_cast_nested`; a pool given as a set is ordered by `_sorted_set`. If the pool then holds both frames and macros, upscale each macro to a sequence of one macro with `as_frame`, so that the bunch is a `FrameBunch` (until 20-Dec-2026, such a pool failed a paranoia assertion). Mutations grow, shrink and swap only the elements of a `MacroBunch`, and global references create new targets only there: the macros of a mixed pool get neither. In paranoia mode, check that the pool holds element classes and is not empty.
3. Turn an integer size `n` into the range `(n, n + 1)`, i.e., exactly `n`. In paranoia mode, check that the range is well formed and that the initial size, if any, lies in it.
4. In paranoia mode, emit syntax hints for a range of a single value written as a tuple (`(3, 4)` means always 3) and for duplicate elements in the pool (suggesting `weights`). `kwargs`, the keywords the factory does not name, are cooked with `extra_parameters` by `cook_extra_parameters` (since 20-Dec-2026; before, they were ignored): those starting with `_` are extra parameters, e.g., `_order=1`, and any other one fails a paranoia check.
5. Default all weights to 1; in paranoia mode, check that there is one weight per element.
6. Choose the kind of bunch; an element that is neither a macro nor a frame fails a paranoia assertion.
7. Create the class. The pool is expanded by repeating each element as many times as its weight, so weights must be integers.
8. Its `successors` uses the initial size if one was given (the same for every instance), otherwise a random number in `[SIZE[0], SIZE[1])`, and draws each element uniformly from the expanded pool.
9. Add the node check on the number of children, `SIZE[0] ≤ out_degree < SIZE[1]`, and, with `max_instances`, the check on the number of instances.
10. Name the class: with `name`, the name is its id too; otherwise `SingleMacro#n`/`SingleFrame#n` for size exactly 1, `MacroArray#n`/`FrameArray#n` for any other fixed size, `MacroBunch#n`/`FrameBunch#n` for a range.
11. Register the class in `SE_DIRECTORY` with `_add_to_directory`, which raises `ByronError` if a frame with the same name is already there, with or without `-O`.
12. Return the class.
