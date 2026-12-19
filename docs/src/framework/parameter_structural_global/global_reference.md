> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# global_reference

Factory function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Returns the class of a global reference, a parameter that points to a macro inside an instance of `target_frame` anywhere in the genome, such as a subroutine call. `target_frame` is a frame class or its name. `first_macro=True` restricts the targets to the first macro of each instance of the frame; `creative_zeal` controls how eagerly new targets are created: an integer adds that many creation slots to the candidates, a float in `[0, 1]` is the probability of forcing a creation.

## Pseudocode

```text
assert creative_zeal is an int or 0 ≤ creative_zeal ≤ 1                                      # (1)
return _global_reference(target_frame, first_macro = bool(first_macro), creative_zeal)       # (2)
```

## Steps

1. Check, with an `assert`, that the zeal is an integer or a probability.
2. Return the cached class. The default of `first_macro` is `False` here, while it is `True` in `_global_reference`.
