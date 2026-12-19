> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _draw

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Draws one of some options, or `None` for a new tree, as a global reference decides whether to create a target. Frame parameters use it to choose between sharing an existing tree and creating one, and, when mutating a shared tree, between moving all the sharing parameters to the new tree (the option `True`) and moving only one (`None`).

## Pseudocode

```text
if options = ∅: return None                                                  # (1)
if zeal is an int: return choice(options + [None] × zeal)                    # (2)
if boolean(p_true = zeal): return None                                       # (3)
return choice(options)                                                       # (3)
```

## Steps

1. With no options, the result is `None`, whatever the zeal.
2. An integer zeal adds that many "creation slots" to the options, and one of them is drawn uniformly: with zeal 0 the result is never `None`, with zeal `n` it is `None` with probability `n / (n + len(options))`.
3. A float zeal is the probability of `None`; otherwise one of the options is drawn uniformly.
