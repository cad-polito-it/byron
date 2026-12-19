> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.__init__

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Creates an empty population for a grammar, identified by its top frame. The extra parameters used to dump individuals are frozen at creation: the global defaults and options as they are now, overridden by `extra_parameters`, so later calls to `set_global_parameter` do not affect this population (W2). With `memory=True`, the population also remembers every individual ever added.

## Pseudocode

```text
assert top_frame is a subclass of SElement                                      # (1)
assert extra_parameters is None or a dict                                       # (1)
self._top_frame ← top_frame                                                     # (2)
self._population_extra_parameters ← DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | (extra_parameters or {})  # (3)
self._individuals ← [];  self.ea_state ← {};  self._generation ← −1             # (4)
self._memory ← ∅ if memory else None                                            # (5)
```

## Steps

1. In paranoia mode, check that `top_frame` is a syntactic element class and that `extra_parameters`, if given, is a dictionary.
2. Store the top frame.
3. Merge the current global extra parameters and options with the given ones, which win.
4. Start with no individuals, an empty `ea_state` (what an EA saves in JSON checkpoints to resume a run), and generation −1: the first `+=` makes it 0.
5. Create the memory set if requested. The genetic operators are not set here; the EAs assign `operators_gen0` and `operators`.
