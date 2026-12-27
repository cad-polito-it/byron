###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / December 2026 / Claude Code (CC)

"""The profiles of Byron: presets of logging and warnings for a use.

A profile sets the level of the logger 'byron', the filter of the friendly
hints (`ByronFriendlyWarning`) and, in a notebook, the width of the output.
It is chosen with an import, which also gives the package:

>>> from byron.notebook import byron  # in a Jupyter notebook
>>> from byron.debug import byron  # while writing a grammar or an evaluator
>>> from byron.production import byron  # for real runs, with 'python -O'

A plain `import byron` applies the profile 'auto', the same as
`from byron.auto import byron`: 'notebook' in a notebook, 'production' with
`-O` or `-OO`, 'debug' otherwise, and never warns about a mismatch. A
profile chosen explicitly sets the level, and warns if it does not suit the
interpreter: 'notebook' with `-O` or outside a notebook, 'debug' with `-O` or
in a notebook, 'production' without it. Since `import byron` always runs
first, the explicit profile replaces the one that 'auto' picked. No profile
changes a level that the application has set, or the level of an
application that set up logging before importing Byron.

The paranoia checks are `assert` statements, so only `-O` turns them off: a
profile cannot. When the checks are on and the user did not choose a profile,
i.e., with a plain `import byron` or with `from byron.auto import byron`, the
profile 'auto' warns once that they slow down the evolution.

If the application set up logging before importing Byron, a friendly warning
says once that Byron's messages go to its handlers, except in production.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = [
    'PROFILES',
    'Profile',
    'apply_profile',
    'auto_profile',
    'current_profile',
]

import os
import sys
import warnings
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from byron import global_symbols
from byron import logging as byron_logging
from byron.user_messages.messaging import ByronFriendlyWarning, ByronPerformanceWarning, _indent_msg

PARANOIA_URL = 'https://cad-polito-it.github.io/byron/paranoia'
PROFILES_URL = 'https://cad-polito-it.github.io/byron/profiles'

# The frames of Byron and of the import machinery, skipped so that a warning
# points at the line of the user that imported the profile
_SKIPPED_FRAMES = (os.path.dirname(__file__), '<frozen importlib')


@dataclass(frozen=True, slots=True)
class Profile:
    """The settings of a profile.

    Attributes
    ----------
    level
        The level of the logger 'byron'.
    hints
        The action of the warnings filter on `ByronFriendlyWarning`, such as
        'default' (once per location) or 'ignore'.
    notebook_width
        The width of the output in a notebook, when neither `JUPYTER_COLUMNS`
        nor `COLUMNS` is set; None leaves it as it is.
    mismatches
        The ways the profile may not suit the interpreter: pairs of a
        predicate, true on a mismatch, and the warning to show then.
    """

    level: int
    hints: Literal['default', 'error', 'ignore', 'always', 'module', 'once']
    notebook_width: int | None
    mismatches: tuple[tuple[Callable[[], bool], str], ...]


# The predicates read the flags from global_symbols when called, so that
# tests can patch them
PROFILES = {
    'notebook': Profile(
        level=byron_logging.INFO,
        hints='once',
        notebook_width=160,
        mismatches=(
            (
                lambda: not global_symbols.paranoia_mode,
                "Profile 'notebook' with optimization: expected 'PYTHONOPTIMIZE=0'"
                + " — the paranoia checks and the friendly hints are asserts, so they are disabled",
            ),
            (
                lambda: not global_symbols.notebook_mode,
                "Profile 'notebook' outside a notebook: expected a Jupyter kernel"
                + " — use 'from byron.debug import byron' in a script",
            ),
        ),
    ),
    'debug': Profile(
        level=byron_logging.INFO,
        hints='default',
        notebook_width=None,
        mismatches=(
            (
                lambda: not global_symbols.paranoia_mode,
                "Profile 'debug' with optimization: expected 'PYTHONOPTIMIZE=0'"
                + " — the paranoia checks and the friendly hints are asserts, so they are disabled",
            ),
            # NOTE[GX]: warn in a notebook too (19-dec-2026)
            (
                lambda: global_symbols.notebook_mode,
                "Profile 'debug' in a notebook: expected a script — use 'from byron.notebook import byron'",
            ),
        ),
    ),
    'production': Profile(
        level=byron_logging.WARNING,
        hints='ignore',
        notebook_width=None,
        mismatches=(
            (
                lambda: global_symbols.paranoia_mode,
                "Profile 'production' without optimization: performances can be significantly impaired"
                + f"\n[see {PARANOIA_URL} for details]",
            ),
        ),
    ),
}


@dataclass(slots=True)
class _State:
    """The profile applied last, whether 'auto' picked it, and whether the
    warnings on the paranoia checks, on the missing packages and on the logging
    have been shown."""

    name: str | None = None
    auto: bool = False
    paranoia_warned: bool = False
    packages_warned: bool = False
    logging_warned: bool = False


_state = _State()


def auto_profile() -> str:
    """Returns the profile that 'auto' picks for the interpreter.

    Returns
    -------
    str
        'notebook' in a notebook, 'production' with `-O` or `-OO`, 'debug'
        otherwise.
    """
    if global_symbols.notebook_mode:
        return 'notebook'
    return 'debug' if global_symbols.paranoia_mode else 'production'


def apply_profile(name: str) -> None:
    """Applies a profile: logging level, friendly hints, notebook width.

    With 'auto', the profile is picked by `auto_profile`, the level of the
    logger is left as it is (`setup_logger` set it, or the application did),
    and the only warnings are those of `_paranoia_warning`
    and `_package_warnings`. Any other profile sets the
    level, unless the application did (`byron.logging._set_own_level`), warns
    once for each way it does not suit the interpreter, and about the missing
    packages (`_package_warnings`). The filter on the friendly
    hints is not installed if Python was given warning options (`-W`), as for
    the other filters of Byron.

    Parameters
    ----------
    name
        'auto', 'notebook', 'debug' or 'production'.
    """
    assert name == 'auto' or name in PROFILES, (
        f"{global_symbols.PARANOIA_VALUE_ERROR}: unknown profile {name!r}: expected 'auto' or one of {list(PROFILES)}"
    )
    auto = name == 'auto'
    if auto:
        name = auto_profile()
    profile = PROFILES[name]

    if not auto:
        # NOTE[GX]: the level of the application is kept; the profile set it
        # in any case until 19-dec-2026 (19-dec-2026)
        byron_logging._set_own_level(profile.level)
    if not sys.warnoptions:
        # The new filter goes first, so it wins over those of the previous
        # profiles; filterwarnings drops an identical one, so at most one
        # filter per action piles up
        warnings.filterwarnings(profile.hints, category=ByronFriendlyWarning)
    if profile.notebook_width is not None:
        byron_logging.set_notebook_width(profile.notebook_width)
    _state.name, _state.auto = name, auto

    if auto:
        # 'import byron' runs before an explicit profile: the warnings follow
        # the profile that will be applied in the end
        requested = _requested_profile()
        # NOTE[GX]: the command line inspects checkpoints and runs no EA: no
        # warning about the paranoia checks (20-dec-2026)
        quiet = requested is not None or 'byron.cli' in _modules_being_imported()
        _paranoia_warning(explicit=quiet)
        _package_warnings(requested or name)
        return
    for mismatch, message in profile.mismatches:
        if mismatch():
            warnings.warn(_indent_msg(message), RuntimeWarning, skip_file_prefixes=_SKIPPED_FRAMES)
    # NOTE[GX]: after a plain 'import byron' with '-O', which picked
    # 'production', an explicit profile reported no missing package
    # (19-dec-2026)
    _package_warnings(name)


def current_profile() -> str | None:
    """Returns the profile applied last, e.g., 'production' or 'debug (auto)'.

    Returns
    -------
    str | None
        The name of the profile, followed by '(auto)' if 'auto' picked it;
        None before any profile is applied.
    """
    if _state.name is None:
        return None
    return f"{_state.name} (auto)" if _state.auto else _state.name


def _requested_profile() -> str | None:
    """Returns the explicit profile being imported, if any.

    `from byron.debug import byron` imports the package first, and so applies
    the profile 'auto', before `debug`. The frames of the import machinery
    on the stack hold the name of each module being imported, e.g.,
    'byron.debug' and 'byron'. They are an implementation detail of CPython:
    if they cannot be read, no explicit profile is assumed.

    Returns
    -------
    str | None
        'notebook', 'debug' or 'production' if `byron.<profile>` is being
        imported, None otherwise.
    """
    explicit = {f'byron.{name}': name for name in PROFILES}
    return next((explicit[m] for m in _modules_being_imported() if m in explicit), None)


def _modules_being_imported() -> list[str]:
    """Returns the names of the modules being imported, innermost first.

    They are read from the frames of the import machinery on the stack, an
    implementation detail of CPython: if they cannot be read, the list is
    empty.
    """
    modules = list()
    try:
        frame = sys._getframe()
        while frame is not None:
            if frame.f_code.co_filename.startswith('<frozen importlib'):
                module = frame.f_locals.get('name')
                if isinstance(module, str):
                    modules.append(module)
            frame = frame.f_back
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (AttributeError, ValueError):  # no sys._getframe, or no frame
        pass
    return modules


def _paranoia_warning(*, explicit: bool) -> None:
    """Warns once that the paranoia checks are on, if no profile was chosen.

    Called by `apply_profile('auto')`. The warning is shown only if the checks
    are on, the user is importing the package or `byron.auto` and not an
    explicit profile (`_requested_profile`), and never under pytest or
    outside the main process. It points at the line of the import.

    Parameters
    ----------
    explicit
        True if an explicit profile is being imported.
    """
    # NOTE[GX]: the warning shown by 'import byron' until 19-dec-2026, now
    # skipped when the user imports an explicit profile (19-dec-2026)
    if (
        _state.paranoia_warned
        or not global_symbols.paranoia_mode
        or global_symbols.test_mode
        or not global_symbols.main_process
        or explicit
    ):
        return
    _state.paranoia_warned = True
    if global_symbols.notebook_mode:
        message = "Paranoia checks are enabled in this notebook: performances can be significantly impaired"
    else:
        message = "Paranoia checks are enabled: performances can be significantly impaired — consider using '-O'"
    warnings.warn(
        _indent_msg(message + f"\n[see {PARANOIA_URL} for details]"),
        ByronPerformanceWarning,
        skip_file_prefixes=_SKIPPED_FRAMES,
    )


def _package_warnings(profile: str) -> None:
    """Warns once about each missing optional package, except in production.

    Called by `apply_profile`: with 'auto', with the profile that will be
    applied in the end, the explicit one being imported or the one 'auto'
    picks; with an explicit profile, with its name. The
    warnings are shown for 'notebook' and 'debug', not for 'production', and
    point at the line of the import.

    Parameters
    ----------
    profile
        'notebook', 'debug' or 'production'.
    """
    # NOTE[GX]: shown by 'import byron' in any case until 19-dec-2026
    # (19-dec-2026)
    if _state.packages_warned or profile == 'production':
        return
    _state.packages_warned = True
    missing = [
        (global_symbols.matplotlib_available, "No 'matplotlib': plotting of individuals will not be available."),
        (global_symbols.joblib_available, "No 'joblib': process-based parallel evaluators will not be available."),
        (global_symbols.psutil_available, "No 'psutil': comprehensive machine information will not be available."),
    ]
    for available, message in missing:
        if not available:
            warnings.warn(_indent_msg(message), RuntimeWarning, skip_file_prefixes=_SKIPPED_FRAMES)


def _logging_warning(profile: str) -> bool:
    """Warns once that logging was set up before the import of Byron.

    Called by `setup_logger(force=False)`, inside an `assert`, as for any
    friendly warning. It is shown only if the application had set up logging,
    so that `import byron` left it alone, and never in production, under pytest
    or outside the main process. It points at the line of the import.

    Parameters
    ----------
    profile
        The profile that will be applied in the end: 'notebook', 'debug' or
        'production'.

    Returns
    -------
    bool
        Always True, for the `assert`.
    """
    # NOTE[GX]: new (27-dec-2026)
    if (
        _state.logging_warned
        or byron_logging._rich_is_active
        or profile == 'production'
        or global_symbols.test_mode
        or not global_symbols.main_process
    ):
        return True
    _state.logging_warned = True
    message = (
        "Logging is already set up: Byron's messages go to the handlers of the application"
        + " — call 'byron.setup_logger()' to use Byron's console"
    )
    warnings.warn(_indent_msg(message), ByronFriendlyWarning, skip_file_prefixes=_SKIPPED_FRAMES)
    return True
