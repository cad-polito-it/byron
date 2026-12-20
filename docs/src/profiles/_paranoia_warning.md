# _paranoia_warning

Function, defined in `src/byron/profiles.py`.

## Overview

Warns once, with a `ByronPerformanceWarning`, that the paranoia checks are enabled and slow down the evolution, and links the [paranoia](https://cad-polito-it.github.io/byron/paranoia) page. `apply_profile('auto')` calls it, so the warning comes with a plain `import byron`, or with `from byron.auto import byron`, but not with an explicit profile such as `from byron.debug import byron`, which imports the package, and so applies `'auto'`, before applying its own. The warning skips the frames of Byron and of the import machinery, so it points at the line of the import. Until 19-Dec-2026, `import byron` showed it whatever the profile. Added on 19-Dec-2026.

## Pseudocode

```text
if already warned or not paranoia_mode or test_mode
   or not main_process or explicit: return                         # (1)
remember the warning                                               # (2)
message ← notebook or terminal message                             # (3)
warn ByronPerformanceWarning(message + link), at the import line   # (4)
```

## Steps

1. Stay silent after the first warning, with `-O`, under pytest, outside the main process, and while an explicit profile or the command line is being imported (`explicit`, from `_requested_profile` and `_modules_being_imported`).
2. Remember that the warning was shown, since `from byron.auto import byron` applies `'auto'` twice.
3. In a notebook, where `-O` is hard to use, state the loss of performance; elsewhere, also suggest `-O`.
4. Warn, at the user's line that imported Byron.
