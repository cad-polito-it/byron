# bunch

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/framework.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/framework.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Creates the class of a frame that holds a bunch of elements drawn from a `pool`: macros (a [`MacroBunch`](../../classes/frame/MacroBunch.md)) or frames (a [`FrameBunch`](../../classes/frame/FrameBunch.md)). `size` is an integer, or a half-open range `(min, max)`, or `(min, max, initial)`; the number of elements is drawn in the range, or is `initial` at creation. `weights` repeat the elements of the pool (equal by default), and `separator` is written between the children of the bunch in the dump.

A string is a macro (also as the whole pool), and a nested list of one element is that element ([`_ungroup`](_ungroup.md)). A pool of macros and alternatives of macros makes a macro bunch, as they are all macros. Parameters are not allowed: an alternative of parameters is written `P1 | P2`. A pool that mixes frames and macros is accepted: each macro becomes a sequence of one macro, and the bunch a frame bunch. Paranoia checks reject an empty pool, an invalid size, an initial size outside the range, and weights that do not match the pool; two debug hints warn about a range that is really a fixed size (half-open ranges) and about duplicates in the pool. An unnamed bunch is `Single(Macro|Frame)#` for size 1, `…Array#` for a fixed size and `…Bunch#` otherwise.

## Pseudocode

```text
pool ← sorted_set(pool), each ungrouped, strings → macros       # [1]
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
    pool: MaybeMacro | abc.Collection[FrameLike | MaybeMacro],
    size: tuple[int, int, int] | tuple[int, int] | int = 1,
    *,
    name: str | None = None,
    max_instances: int | None = None,
    weights: Sequence[int] | None = None,
    separator: str | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    def _debug_hints() -> bool:
        if not isinstance(original_size, int) and size[0] + 1 == size[1]:
            syntax_warning_hint(
                f"Ranges are half open: the size of this macro bunch is always {size[0]}"
                + f" — did you mean 'size={size[0]}'?",
                stacklevel_offset=1,
            )
        if len(pool) > len(set(pool)):
            syntax_warning_hint(
                "Found duplicate macros in pool — considering using 'weights'",
                stacklevel_offset=1,
            )
        return True

    assert check_valid_types(size, int, abc.Collection)
    # [step 1]
    # NOTE[CC]: a string is a macro, cast by `as_macro`, both as the whole
    # pool and as an element of it; it is checked first, as a `str` is a
    # collection too (20-dec-2026)
    if isinstance(pool, str) or (isinstance(pool, type) and issubclass(pool, Macro)):
        pool = [pool]
    pool = [as_macro(e) if isinstance(e, str) else e for e in map(_ungroup, _sorted_set(pool))]
    # [step 2]
    # NOTE[CC]: a pool that mixes frames and macros was rejected; each macro
    # now becomes a sequence of one macro, and the bunch a frame bunch, which
    # all operators already handle (20-dec-2026)
    if any(issubclass(e, FrameABC) for e in pool) and any(issubclass(e, Macro) for e in pool):
        pool = [as_frame(e) if issubclass(e, Macro) else e for e in pool]
    # [step 3]
    assert not pool or any(check_valid_type(t, SElement, subclass=True) for t in pool)
    assert check_valid_length(pool, 1)

    original_size = size
    if isinstance(size, int):
        size = (size, size + 1)
    else:
        assert len(size) == 2 or len(size) == 3, (
            f"{PARANOIA_VALUE_ERROR}: Not a half open range [min, max) with optional initial"
        )
    assert 0 <= size[0] < size[1], f"{PARANOIA_VALUE_ERROR}: Min size is {size[0]} and max size is {size[1] - 1}"
    assert len(size) != 3 or size[0] <= size[2] < size[1], (
        f"{PARANOIA_VALUE_ERROR}: Initial size {size[2]} is not in [{size[0]}, {size[1]})"
    )

    assert _debug_hints()
    # [step 4]
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)

    # [step 5]
    if weights is None:
        weights = [1] * len(pool)
    else:
        assert len(weights) == len(pool), f"{PARANOIA_VALUE_ERROR}: Number of weights non coherent with pool size"

    # [step 6]
    if all(issubclass(e, Macro) for e in pool):
        class_type = MacroBunch
    elif all(issubclass(e, FrameABC) for e in pool):
        class_type = FrameBunch
    else:
        assert False, (
            f"{PARANOIA_VALUE_ERROR}: invalid element in pool: expected frames, macros or strings"
            + " — for a choice of parameters, write an alternative, e.g., 'P1 | P2'"
        )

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
    # White parentheses: ⦅ ⦆  (U+2985, U+2986)
    if class_type == MacroBunch:
        t = 'Macro'
    elif class_type == FrameBunch:
        t = 'Frame'
    else:
        assert False, f"{PARANOIA_TYPE_ERROR}: {class_type} is not a valid class type"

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
