> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _package_warnings

Function, defined in `src/byron/profiles.py`.

## Overview

Warns once, with a `RuntimeWarning` each, about the missing optional packages: `matplotlib` (plotting of individuals), `joblib` (process-based parallel evaluators) and `psutil` (comprehensive machine information). `apply_profile('auto')` calls it with the profile applied in the end: the explicit one being imported (`_requested_profile`), or the one `'auto'` picks. The warnings are shown for `'notebook'` and `'debug'`, not for `'production'`, and point at the line of the import. Until 19-Dec-2026, `import byron` showed them in any case. Added on 19-Dec-2026.

## Pseudocode

```text
if already warned or profile = 'production': return              # (1)
remember the warnings                                             # (2)
for each of matplotlib, joblib, psutil:                           # (3)
    if not available: warn RuntimeWarning(what will be missing)   # (3)
```

## Steps

1. Stay silent in production, and after the first call.
2. Remember that the warnings were shown, since `from byron.auto import byron` applies `'auto'` twice.
3. Warn about each package that `global_symbols` found missing, at the user's line that imported Byron.
