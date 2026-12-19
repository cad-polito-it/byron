> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Randy._save_state

Private method of `Randy`, defined in `src/byron/randy/main.py`.

## Overview

Records the current state as the one expected at the next call. Together with `_check_saved_state`, it detects in paranoia mode whether the generator was used outside its methods, e.g., by code that touched `_generator` directly. It returns `True`, to be used inside `assert`.

## Pseudocode

```text
self._saved_state ← self.state  # (1)
return True                     # (2)
```

## Steps

1. Store a copy of the current state.
2. Return `True`.
