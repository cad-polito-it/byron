> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy.seed

Method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Reseeds the generator, replacing it with a new `random.Random(seed)`. A `None` seed (non-reproducible results) triggers a syntax hint, except in notebooks. The call counter restarts from zero, so a reseeded generator is in the same state as a new `Randy(seed)`.

## Pseudocode

```text
assert seed is not None or notebook_mode or syntax_warning_hint(…)  # (1)
self._generator ← random.Random(seed)                              # (2)
self._calls ← 0                                                    # (3)
assert self._save_state()                                          # (4)
```

## Steps

1. In paranoia mode, with a `None` seed outside a notebook, emit a hint that results will not be reproducible. The hint function must return a true value for the `assert` to pass.
2. Create a new generator with the seed.
3. Reset the call counter.
4. In paranoia mode, record the new state.
