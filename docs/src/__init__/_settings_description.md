# _settings_description

| 🖌️ |  |
| --- | --- |
| **Source** | [`__init__.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/__init__.py) |
| **Code time** | 27-Dec-2026 10:01:07 |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 27-Dec-2026 10:01:07 |

## Overview

Returns one line for the welcome, the mode: the paranoia checks with the friendly warnings, and the profile, marked as guessed if picked by `auto`. The friendly warnings are off with `-O`, since they are issued inside `assert`s, or if a warnings filter ignores `ByronFriendlyWarning`. The line ends with `⚠️ external log handler` if Byron's handler is not attached to the logger `byron`, e.g., because the application set up logging before the import. Used by [`welcome`](welcome.md).

## Pseudocode

```text
name, auto ← current_profile() split at the space; guessed ← ' (guessed)' if auto      # [1]
action ← first warnings filter on ByronFriendlyWarning, any message and module,
         or 'default'                                                                  # [2]
paranoia ← 'Paranoid' or 'Not paranoid'; friendly ← 'with' if paranoid and not ignored # [3]
mark an external log handler; return the line                                          # [4]
```

## Implementation

```python
def _settings_description() -> str:
    # NOTE[GX]: new, for the welcome (27-dec-2026)
    import warnings

    # [step 1]
    name, _, auto = str(current_profile()).partition(' ')  # e.g., 'debug (auto)'
    guessed = ' (guessed)' if auto else ''
    # [step 2]
    # the first filter on every message and module of the category wins
    action = next(
        (
            action
            for action, message, category, module, line in warnings.filters
            if message is None and module is None and not line and issubclass(ByronFriendlyWarning, category)
        ),
        'default',
    )
    # [step 3]
    paranoia = 'Paranoid' if paranoia_mode else 'Not paranoid'
    friendly = 'with' if paranoia_mode and action != 'ignore' else 'without'
    # [step 4]
    # NOTE[GX]: warn if the messages are not printed by Byron (27-dec-2026)
    external = '' if logging._handler in logging.logger.handlers else ' · ⚠️ external log handler'
    return f'Mode: {paranoia} {friendly} friendly warnings · {name} profile{guessed}{external}'
```
