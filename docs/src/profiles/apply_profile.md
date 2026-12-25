# apply_profile

| 🖌️ |  |
| --- | --- |
| **Source** | [`profiles.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/profiles.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Applies a profile: the logging level, the filter on the friendly hints and the notebook width. With `auto`, the profile is picked by [`auto_profile`](auto_profile.md), the level of the logger is left as it is ([`setup_logger`](../logging/setup_logger.md) set it, or the application did), and the only warnings are those of [`_paranoia_warning`](_paranoia_warning.md) and [`_package_warnings`](_package_warnings.md). Any other profile sets the level, unless the application did ([`byron.logging._set_own_level`](../logging/_set_own_level.md)), warns once for each way it does not suit the interpreter, and about the missing packages. The filter on the friendly hints is not installed if Python was given warning options (`-W`). A plain `import byron` applies `auto`; `from byron.debug import byron` and the like apply theirs after it. An unknown name fails an `assert`, in paranoia mode only.

## Pseudocode

```text
assert name = 'auto' ∨ name ∈ PROFILES                                              # [1]
auto ← name = 'auto'; if auto: name ← auto_profile(); profile ← PROFILES[name]       # [2]
if ¬auto: set the level of the logger                                               # [3]
if no -W options: install the filter on ByronFriendlyWarning                         # [4]
if profile.notebook_width: set the notebook width                                    # [5]
remember name, auto in _state                                                        # [6]
if auto: _paranoia_warning(explicit ← a profile is being imported or the CLI), _package_warnings(requested or name); return   # [7]
for each mismatch of the profile: warn if its predicate is true                      # [8]
_package_warnings(name)                                                              # [9]
```

## Implementation

```python
def apply_profile(name: str) -> None:
    # [step 1]
    # paranoia only
    assert name == 'auto' or name in PROFILES, ...
    # [step 2]
    auto = name == 'auto'
    if auto:
        name = auto_profile()
    profile = PROFILES[name]

    # [step 3]
    # NOTE[GX]: the level of the application is kept; the profile set it
    # in any case until 19-dec-2026 (19-dec-2026)
    if not auto:
        byron_logging._set_own_level(profile.level)
    # [step 4]
    # the new filter goes first, so it wins over those of the previous
    # profiles; filterwarnings drops an identical one
    if not sys.warnoptions:
        warnings.filterwarnings(profile.hints, category=ByronFriendlyWarning)
    # [step 5]
    if profile.notebook_width is not None:
        byron_logging.set_notebook_width(profile.notebook_width)
    # [step 6]
    _state.name, _state.auto = name, auto

    if auto:
        # [step 7]
        # 'import byron' runs before an explicit profile: the warnings follow
        # the profile that will be applied in the end
        requested = _requested_profile()
        # NOTE[GX]: the command line inspects checkpoints and runs no EA: no
        # warning about the paranoia checks (20-dec-2026)
        quiet = requested is not None or 'byron.cli' in _modules_being_imported()
        _paranoia_warning(explicit=quiet)
        _package_warnings(requested or name)
        return
    # [step 8]
    # the warnings point at the line of the user, see _SKIPPED_FRAMES
    for mismatch, message in profile.mismatches:
        if mismatch():
            warnings.warn(_indent_msg(message), RuntimeWarning, skip_file_prefixes=_SKIPPED_FRAMES)
    # [step 9]
    # NOTE[GX]: after a plain 'import byron' with '-O', which picked
    # 'production', an explicit profile reported no missing package (19-dec-2026)
    _package_warnings(name)
```
