# _recursive_unroll

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/graph_tools.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/graph_tools.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Unrolls a frame or macro type over a graph and returns its root. A string is first resolved by name in `SE_DIRECTORY`. `depths` counts, for each frame with a `DEPTH_LIMIT` (e.g., a [`bnf`](../../framework/bnf/bnf.md)), how many instances of it enclose `top`; the count is copied, then increased, and [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) is raised if a frame would be nested in itself more than its limit. The work is done by [`_unroll_frame`](_unroll_frame.md) or [`_unroll_macro`](_unroll_macro.md); any other element raises `NotImplementedError`. A note in the code explains that `singledispatch` cannot be used because the dispatch is on the value of `top`, which is a type.

## Pseudocode

```text
if top is a name: top ← the element of that name in SE_DIRECTORY         # [1]
depths ← copy of depths; limit ← top.DEPTH_LIMIT                         # [2]
if limit: depths[top] += 1; if depths[top] > limit: fail                 # [2]
if top is a frame: _unroll_frame; elif a macro: _unroll_macro; else raise   # [3]
return the new node                                                      # [4]
```

## Implementation

```python
def _recursive_unroll(top, G, depths=None) -> int:
    # [step 1]
    if isinstance(top, str):
        top = next(se for se in SE_DIRECTORY if se == top)
    # [step 2]
    depths = dict(depths or dict())
    limit = getattr(top, 'DEPTH_LIMIT', None)
    if limit is not None:
        depths[top] = depths.get(top, 0) + 1
        if depths[top] > limit:
            raise ByronOperatorFailure(f"{top!r} is nested more than {limit} times")
    # [step 3]
    if issubclass(top, FrameABC):
        new_node = _unroll_frame(top, G, depths)
    elif issubclass(top, Macro):
        new_node = _unroll_macro(top, G)
    else:
        raise NotImplementedError(f"{top!r}")
    # [step 4]
    return new_node
```
