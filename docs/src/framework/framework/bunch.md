# bunch

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 20-Dec-2026 22:14:19 |
| **Commit** | [`7a7e540`](https://github.com/cad-polito-it/byron/commit/7a7e540450df4574501b727eed17d599051317f3) *feat(framework): math-like notation for frames* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Creates the class of a frame that holds a bunch of elements drawn from a `pool`: macros (a [`MacroBunch`](../../classes/frame/MacroBunch.md)) or frames (a [`FrameBunch`](../../classes/frame/FrameBunch.md)). `size` is an integer, or a half-open range `(min, max)`, or `(min, max, initial)`; the number of elements is drawn in the range, or is `initial` at creation. `weights` repeat the elements of the pool (equal by default), and `separator` is written between the children of the bunch in the dump.

A string is a macro (also as the whole pool); a nested list or tuple a sequence; a nested set an alternative. A pool that mixes frames and macros is accepted: each macro becomes a sequence of one macro, and the bunch a frame bunch. Paranoia checks reject an empty pool, an invalid size, an initial size outside the range, and weights that do not match the pool; two debug hints warn about a range that is really a fixed size (half-open ranges) and about duplicates in the pool. An unnamed bunch is `Single(Macro|Frame)#` for size 1, `…Array#` for a fixed size and `…Bunch#` otherwise.

## Pseudocode

```text
pool ← cast every element (string → macro, nested → frame)       # [1]
if the pool mixes frames and macros: macros → sequences          # [2]
assert pool non-empty; normalize size to (min, max[, initial])   # [3]
assert 0 ≤ min < max, min ≤ initial < max; debug hints           # [3]
extra ← cook_extra_parameters(...)                               # [4]
weights ← 1 for each, or the given (same length as pool)         # [5]
class_type ← MacroBunch if all macros else FrameBunch            # [6]
T ← new class with SIZE, POOL (each element repeated by weight)  # [7]
    T.successors ← n random choices of POOL, n from the size     # [7]
add check: min ≤ out degree < max                                # [8]
if max_instances: add the instances check                        # [8]
name T: given | Single | Array | Bunch                           # [9]
add T to SE_DIRECTORY; return T                                  # [10]
```

## Implementation

```python
def bunch(
    pool, size=1, *, name=None, max_instances=None, weights=None, separator=None, extra_parameters=None, **kwargs
):
    def _debug_hints() -> bool:
        if not isinstance(original_size, int) and size[0] + 1 == size[1]:
            syntax_warning_hint(
                f"Ranges are half open: the size of this macro bunch is always {size[0]} — did you mean 'size={size[0]}'?",
                stacklevel_offset=1,
            )
        if len(pool) > len(set(pool)):
            syntax_warning_hint("Found duplicate macros in pool — considering using 'weights'", stacklevel_offset=1)
        return True

    assert check_valid_types(size, int, abc.Collection)
    # [step 1]
    # NOTE[CC]: a string is a macro, both as the whole pool and as an element;
    # checked first, as a `str` is a collection too (20-dec-2026)
    if isinstance(pool, str) or (isinstance(pool, type) and issubclass(pool, Macro)):
        pool = [pool]
    pool = [as_macro(e) if isinstance(e, str) else _cast_nested(e) for e in _sorted_set(pool)]
    # [step 2]
    # NOTE[CC]: each macro becomes a sequence of one macro, and the bunch a
    # frame bunch (20-dec-2026)
    if any(issubclass(e, FrameABC) for e in pool) and any(issubclass(e, Macro) for e in pool):
        pool = [as_frame(e) if issubclass(e, Macro) else e for e in pool]
    # [step 3]
    assert not pool or any(check_valid_type(t, SElement, subclass=True) for t in pool)
    assert check_valid_length(pool, 1)
    original_size = size
    if isinstance(size, int):
        size = (size, size + 1)
    else:
        assert len(size) == 2 or len(size) == 3, ...
    assert 0 <= size[0] < size[1], ...
    assert len(size) != 3 or size[0] <= size[2] < size[1], ...
    assert _debug_hints()
    # [step 4]
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)
    # [step 5]
    if weights is None:
        weights = [1] * len(pool)
    else:
        assert len(weights) == len(pool), ...
    # [step 6]
    if all(issubclass(e, Macro) for e in pool):
        class_type = MacroBunch
    elif all(issubclass(e, FrameABC) for e in pool):
        class_type = FrameBunch
    else:
        assert False, ...

    # [step 7]
    class T(class_type, FrameABC):
        SIZE = size
        POOL = tuple(sum(([m] * w for m, w in zip(pool, weights)), start=list()))
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances
        SEPARATOR = separator
        __slots__ = []  # Preventing the automatic creation of __dict__

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            if len(size) == 3:
                n_macros = size[2]
            else:
                n_macros = rrandom.random_int(T.SIZE[0], T.SIZE[1])
            return [rrandom.choice(T.POOL) for _ in range(n_macros)]

    # [step 8]
    T.add_node_check(partial(_check_out_degree, min_=size[0], max_=size[1]))
    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))
    # [step 9]
    t = 'Macro' if class_type == MacroBunch else 'Frame'
    if name:
        T._patch_info(custom_class_id=name)
    elif size == (1, 2):
        T._patch_info(name=f'Single{t}#')
    elif size[1] - size[0] == 1:
        T._patch_info(name=f'{t}Array#')
    else:
        T._patch_info(name=f'{t}Bunch#')
    # [step 10]
    _add_to_directory(T)
    return T
```
