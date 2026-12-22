# apply_profile

Function, defined in `src/byron/profiles.py`.

## Overview

Applies a profile of `PROFILES`, or `'auto'`: the level of the logger `'byron'`, the warnings filter on the friendly hints (`ByronFriendlyWarning`), and, for `'notebook'`, the width of the output in a notebook. `import byron` calls it with `'auto'`, and each of `src/byron/auto.py`, `debug.py`, `notebook.py` and `production.py` with its own name, after that. With `'auto'` the level is left as `setup_logger` or the application set it, and the only warnings are those on the paranoia checks (`_paranoia_warning`), when no explicit profile is being imported, and on the missing optional packages (`_package_warnings`), unless the profile applied in the end is `'production'`. A profile chosen explicitly sets the level, unless the application did (`_set_own_level`), warns with a `RuntimeWarning` when it does not suit the interpreter, and about the missing optional packages (`_package_warnings`); the warnings skip the frames of Byron and of the import machinery, so they point at the line that imported the profile. Added on 19-Dec-2026.

## Pseudocode

```text
assert name is 'auto' or in PROFILES                                     # (1)
auto ← name = 'auto';  if auto: name ← auto_profile()                    # (1)
profile ← PROFILES[name]                                                 # (1)
if not auto: _set_own_level(profile.level)                               # (2)
if no -W options: filterwarnings(profile.hints, ByronFriendlyWarning)    # (3)
if profile.notebook_width: set_notebook_width(profile.notebook_width)    # (4)
state ← (name, auto)                                                     # (5)
if auto:                                                                 # (6)
    requested ← _requested_profile()                                     # (6)
    quiet ← requested is not None or 'byron.cli' ∈ _modules_being_imported()  # (6)
    _paranoia_warning(explicit = quiet)                                  # (6)
    _package_warnings(requested or name);  return                        # (6)
for each (mismatch, message) in profile.mismatches:                      # (7)
    if mismatch(): warn RuntimeWarning(message)                          # (7)
_package_warnings(name)                                                  # (8)
```

## Steps

1. Resolve `'auto'` with `auto_profile`; an unknown name fails the paranoia check.
2. An explicit profile sets the level of the logger: INFO for `'notebook'` and `'debug'`, WARNING for `'production'`. A level that the application set, before or after the import, is kept, and so is the level of an application that set up logging before the import (`_set_own_level`); until 19-Dec-2026 the profile set the level in any case.
3. Unless Python was given `-W` options, put first a filter on the friendly hints: `'once'` (each message once) for `'notebook'`, `'default'` (once per location) for `'debug'`, `'ignore'` for `'production'`. The filter goes before those of the profiles applied earlier, so it wins; `warnings.filterwarnings` drops an identical entry, so they do not pile up.
4. `'notebook'` sets the width of the output that `_notebook_width` uses when neither `JUPYTER_COLUMNS` nor `COLUMNS` is set (160).
5. Record the profile, for `current_profile`.
6. With `'auto'`, find the explicit profile being imported, if any (`_requested_profile`): `import byron` runs before it. Warn about the paranoia checks if they are on, there is none, and the command line (`byron.cli`, which runs no EA) is not being imported (`_paranoia_warning`), and about the missing optional packages unless the profile applied in the end is `'production'` (`_package_warnings`); then stop.
7. Warn once for each way an explicit profile does not suit the interpreter: `'notebook'` with `-O` and outside a notebook (two warnings, in this order, if both apply), `'debug'` with `-O` and in a notebook (likewise), `'production'` without it.
8. Warn about the missing optional packages (`_package_warnings`), unless they were already reported. Until 19-Dec-2026 only `'auto'` did, so after a plain `import byron` under `-O`, which picked `'production'`, an explicit `'notebook'` or `'debug'` reported nothing.
