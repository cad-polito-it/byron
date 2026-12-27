# setup_logger

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 24-Dec-2026 12:56:04 |
| **Commit** | [`2d7f89f`](https://github.com/cad-polito-it/byron/commit/2d7f89f610c7d208de2d68ea89372a35a2415d50) *feat(logging): deprecate byron.logger.setLevel in favor of set_level* |
| **Doc time** | 27-Dec-2026 15:00:00 |

## Overview

Sets up the logging of Byron. With `force`, the default, or if the application [has not set up logging](_logging_is_set_up.md), Byron takes control: the logger `byron` gets Byron's handler, which writes on the console of the progress bars, and stops propagating to the root logger; its level is set only if it has none, to [`_default_level()`](_default_level.md). Nothing else is touched: the root logger, the other loggers of the application and the Python warnings keep their configuration.

In any case it sets two flags: `_rich_is_active`, so that [`_strip_markup`](_strip_markup.md) keeps the markup that Rich renders, and `_draw_bars`, whether the progress bars can be drawn: not in a notebook, in a dumb terminal, or when the output is redirected to a file or a pipe ([`start_progress`](start_progress.md) logs the bars that are not drawn), with the reason why they cannot in `_no_bars_reason`, for the [welcome](../__init__/_log_description.md). `import byron` calls it with `force=False`, and after a [bare `import byron`](../__init__/_is_bare_import.md), not, e.g., `from byron.notebook import byron`, a logging left to the application is told by [`_logging_warning`](../profiles/_logging_warning.md). It is idempotent: calling it again adds no handler and keeps a level set in the meantime.

## Pseudocode

```text
if force ∨ logging is not set up:                                                       # [1]
    add the handler if missing; propagate ← False; set the level if NOTSET              # [1]
rich_is_active ← the handler is there                                                   # [2]
draw_bars ← ¬notebook ∧ the console is interactive ∧ its file is a terminal             # [2]
if ¬force ∧ ¬rich_is_active ∧ bare import: assert _logging_warning(automatic profile)   # [3]
```

## Implementation

```python
def setup_logger(force: bool = True) -> None:
    global _draw_bars, _no_bars_reason, _own_level, _rich_is_active
    # [step 1]
    # NOTE[GX]: `force` tells whether to take control of a logging that the
    # application has already set up; the flags are set, and the warnings
    # issued, in any case (27-dec-2026)
    if force or not _logging_is_set_up():
        if _handler not in logger.handlers:
            logger.addHandler(_handler)
        logger.propagate = False
        if logger.level == logging.NOTSET:
            _own_level = _default_level()
            _set_threshold(logger, _own_level)
    # [step 2]
    _rich_is_active = _handler in logger.handlers
    # NOTE[GX]: a bar is drawn only if the user can enjoy it, i.e., not in a
    # notebook, not in a dumb terminal, and not when the output is redirected;
    # `isatty` since FORCE_COLOR makes Rich take a file for a terminal
    # (27-dec-2026)
    if notebook_mode:
        _no_bars_reason = 'in a notebook'
    elif not _console.file.isatty():
        _no_bars_reason = 'redirected output'
    elif not _console.is_interactive:
        _no_bars_reason = 'non-interactive terminal'
    else:
        _no_bars_reason = ''
    _draw_bars = not _no_bars_reason
    # NOTE[GX]: the Python warnings are no longer captured on the logger
    # 'py.warnings' (logging.captureWarnings): Python shows them as usual
    # (19-dec-2026)
    # [step 3]
    if not force and not _rich_is_active:
        # lazy imports, as the package and `profiles` import this module
        from byron import _is_bare_import
        from byron.profiles import _logging_warning, auto_profile

        # NOTE[GX]: only after a bare 'import byron', not, e.g., 'from
        # byron.notebook import byron' (27-dec-2026)
        # a friendly warning, hence inside an assert
        assert not _is_bare_import() or _logging_warning(auto_profile())
```
