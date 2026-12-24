# _package_warnings

Function.

| | |
| --- | --- |
| Source | `profiles.py` |
| Code last changed | `566f5a5`, 2026-12-19, version 0.8a1.dev70 (fix(profiles): align the profiles with their user page) |
| Page written | 2026-12-24 |

## Overview

Warns once about each missing optional package (`matplotlib`, `joblib`, `psutil`), except in production. Called by [`apply_profile`](apply_profile.md): with `auto`, with the profile that will be applied in the end (the explicit one being imported, or the one `auto` picks); with an explicit profile, with its name. The warnings (`RuntimeWarning`) are shown for `notebook` and [`debug`](../logging/debug.md), and point at the line of the import.

## Pseudocode

```text
if already warned ∨ profile = 'production': return                         # [1]
warned ← True                                                              # [2]
for each (available, message) of the optional packages: if ¬available: warn   # [3]
```

## Implementation

```python
def _package_warnings(profile: str) -> None:
    # [step 1]
    # NOTE[CC]: shown by 'import byron' in any case until 19-dec-2026
    # (19-dec-2026)
    if _state.packages_warned or profile == 'production':
        return
    # [step 2]
    _state.packages_warned = True
    # [step 3]
    missing = [
        (global_symbols.matplotlib_available, "No 'matplotlib': plotting of individuals will not be available."),
        (global_symbols.joblib_available, "No 'joblib': process-based parallel evaluators will not be available."),
        (global_symbols.psutil_available, "No 'psutil': comprehensive machine information will not be available."),
    ]
    for available, message in missing:
        if not available:
            warnings.warn(_indent_msg(message), RuntimeWarning, skip_file_prefixes=_SKIPPED_FRAMES)
```
