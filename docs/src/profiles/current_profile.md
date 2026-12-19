> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# current_profile

Function, exported as `byron.current_profile`, defined in `src/byron/profiles.py`.

## Overview

Returns the name of the profile applied last, followed by `(auto)` if `'auto'` picked it, e.g., `'debug (auto)'` after a plain `import byron`, or `'production'` after `from byron.production import byron`; None before any profile is applied. Added on 19-Dec-2026.

## Pseudocode

```text
if no profile applied: return None                        # (1)
return name + ' (auto)' if picked by 'auto' else name      # (2)
```

## Steps

1. Before `import byron` has finished, no profile is applied.
2. Return the name, marked when `'auto'` picked it.
