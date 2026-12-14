# _recursive_unroll

Private function, defined in `/src/byron/operators/graph_tools.py`.

## Overview

Dispatches the unrolling of a syntactic element: frames go to `_unroll_frame`, macros to `_unroll_macro`. It accepts the name of an element as well, which it resolves through `SE_DIRECTORY`. It returns the root node of the new subtree. There is no limit on depth or size, so recursive grammars may overflow the Python stack (known bug H1).

## Pseudocode

```text
if top is a str: top ← first element of SE_DIRECTORY equal to top  # (1)
if top is a frame type: n ← _unroll_frame(top, G)                    # (2)
else if top is a macro type: n ← _unroll_macro(top, G)               # (2)
else: raise NotImplementedError                                      # (2)
return n                                                             # (3)
```

## Steps

1. If `top` is a string, replace it with the element of `SE_DIRECTORY` that compares equal to it. The lookup is a linear scan, which still works after a frame was renamed (PROBLEMS.md L18); if no element matches, `StopIteration` is raised.
2. Unroll a `FrameABC` subclass with `_unroll_frame`, a `Macro` subclass with `_unroll_macro`; anything else raises `NotImplementedError`.
3. Return the root node of the new subtree.
